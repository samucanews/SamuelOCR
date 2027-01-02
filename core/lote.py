"""Disponibilidade local e repetição explícita antes da prévia de nomes."""
import errno
import os
from pathlib import Path
import stat
import subprocess
import tempfile

import nomenclatura

# sys/stat.h do macOS e atributos FILE_ATTRIBUTE_* do Windows.
DATALESS = getattr(stat, 'SF_DATALESS', 0x40000000)
OFFLINE = 0x1000 | 0x40000 | 0x400000  # offline, recall on open/data access
CLOUD = 'conteúdo indisponível no dispositivo'
RETRY = 'Tentar novamente só os pendentes'


class Unavailable(OSError):
    pass


def check(path):
    info = path.stat()
    if getattr(info, 'st_flags', 0) & DATALESS or getattr(info, 'st_file_attributes', 0) & OFFLINE:
        raise Unavailable()
    if not stat.S_ISREG(info.st_mode):
        raise IsADirectoryError()


def reason(exc):
    if isinstance(exc, Unavailable):
        return CLOUD
    if isinstance(exc, FileNotFoundError):
        return 'arquivo ou componente ausente'
    if isinstance(exc, IsADirectoryError):
        return 'selecione um arquivo'
    if isinstance(exc, PermissionError):
        return 'acesso negado'
    if isinstance(exc, OSError):
        if exc.errno in (errno.EDEADLK, errno.EAGAIN, errno.ETIMEDOUT):
            return 'leitura temporariamente indisponível'
        if exc.errno == errno.ENOSPC:
            return 'espaço insuficiente'
        return 'erro de leitura ou gravação'
    if isinstance(exc, subprocess.CalledProcessError):
        log = str(exc.stderr or '')
        if 'UnidentifiedImageError' in log or 'image file is truncated' in log:
            return 'imagem inválida ou incompleta'
        if 'Resource deadlock avoided' in log:
            return 'leitura temporariamente indisponível'
        return 'falha na conversão'
    if isinstance(exc, ValueError):
        return 'sem texto útil'
    return 'não foi possível processar'


def retry(total, failures):
    if os.environ.get('SAMUELOCR_TESTE_INSTALADOR') == '1':
        return False
    lines = [f'{i:02d} · {nomenclatura.safe(path.name)} — {issue}'
             for i, (path, issue) in failures.items()]
    summary = f'{total-len(lines)} de {total} arquivos processados. Pendentes — {len(lines)}.'
    if any('indisponível' in issue for _, issue in failures.values()):
        summary += '\nSe estiverem na nuvem, disponibilize os arquivos off-line antes de tentar de novo.'
    page = 0
    while True:
        options = ['Continuar com os disponíveis' if total > len(lines) else 'Concluir sem documentos', RETRY]
        if page + 5 < len(lines):
            options.append('Próxima página')
        if page:
            options.append('Página anterior')
        answer = nomenclatura.ask(summary + '\n\n' + '\n'.join(lines[page:page+5]),
                                  options, title='SamuelOCR · Arquivos pendentes')
        if answer == 'Próxima página':
            page += 5
        elif answer == 'Página anterior':
            page -= 5
        elif not answer:
            return None
        else:
            return answer == RETRY


def collect(paths, process, prompt=None):
    pending = dict(enumerate(paths, 1))
    while True:
        failures = {}
        for i, path in pending.items():
            try:
                check(path)
                process(i, path)
            except Exception as exc:
                failures[i] = (path, reason(exc))
        if not failures or not prompt:
            return failures
        decision = prompt(len(paths), failures)
        if decision is None:
            return None
        if not decision:
            return failures
        pending = {i: path for i, (path, _) in failures.items()}


def save(paths, converter, prompt=retry):
    paths = [Path(p).absolute() for p in paths]
    with tempfile.TemporaryDirectory() as tmp:
        rows = {}
        def stage(i, path):
            body = converter(path)
            if not body.strip():
                raise ValueError()
            target = Path(tmp)/f'{i}.md'
            target.write_text(body, encoding='utf8')
            rows[i] = (i, path, target)

        failures = collect(paths, stage, prompt)
        if failures is None:
            return None
        if os.environ.get('SAMUELOCR_TESTE_INSTALADOR') == '1' and failures:
            raise SystemExit('Falha na conversão de teste.')
        if rows:
            ordered = [rows[i] for i in sorted(rows)]
            targets = nomenclatura.preview(ordered)
            if targets is None:
                return None
            nomenclatura.publish(ordered, targets)
        return len(rows)
