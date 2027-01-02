"""Leitura sequencial de ZIP em diretório temporário privado."""
from pathlib import Path
import re
import tempfile
import zipfile
import metadados

SUPPORTED = set('.pdf .png .jpg .jpeg .webp .bmp .tif .tiff .heic .heif .md .markdown .txt .docx .xlsx .pptx .xls .csv .html .htm'.split())
LIMIT = 128 * 1024**2
TOTAL = 512 * 1024**2
MAX_COUNT = 200


def redact(text, *, photo=False):
    text = metadados.filter_export(text,photo=photo)
    # Retirar o caminho do arquivo de origem gerado por versões anteriores do MarkItDown.
    return re.sub(r'(?im)^Content from the zip file .*$', 'Conteúdo do ZIP', text)


def normalize_heading(text):
    return text.replace('## Transcrição bruta (auditoria)\n','## Transcrição\n',1) if 'Gerado pelo SamuelOCR' in text else text


def useful(text):
    text=normalize_heading(text)
    if text.startswith('# ') and '\nItens com texto — ' in text and '## Item ZIP ' in text:
        return True
    if 'Sem texto legível. Consulte o arquivo original.' in text or 'Itens com texto — 0 de ' in text:
        return False
    body = text.split('## Transcrição\n', 1)[-1].split('## Resumo auxiliar')[0]
    body = re.sub(r'<details>.*?</details>', '', body, flags=re.S)
    body = re.sub(r'(?im)^(?:##+ .*|Content from the zip file .*|Conteúdo do ZIP|\*Gerado pelo SamuelOCR.*)$', '', body)
    return bool(re.search(r'[^\W_]',body))


def unpack(path, convert, footer):
    sections, issues = [], []
    total = 0
    with zipfile.ZipFile(path) as archive, tempfile.TemporaryDirectory() as tmp:
        entries = [e for e in archive.infolist() if not e.is_dir() and not e.filename.startswith('__MACOSX/')]
        if len(entries)>MAX_COUNT:
            issues.append('Limite de 200 itens atingido. Divida o ZIP.')
        for i,item in enumerate(entries[:MAX_COUNT],1):
            name = ' '.join(item.filename.replace('\\','/').split('/')[-1].split())
            ext = Path(name).suffix.lower()
            label = f'{i:03d} · {name}'
            if ext not in SUPPORTED or item.flag_bits & 1 or item.file_size>LIMIT or total+item.file_size>TOTAL:
                issues.append(label+' — formato, senha ou tamanho impede a leitura.')
                continue
            total += item.file_size
            target = Path(tmp)/('item'+ext)
            try:
                with archive.open(item) as src, target.open('wb') as dst:
                    while chunk := src.read(1024**2):
                        dst.write(chunk)
                data = metadados.filter_export(redact(convert(target)),extracted=True)
                if not useful(data):
                    raise ValueError('Sem texto')
                data = re.sub(r'^# item\.[^\n]+',lambda _: '# '+name,data,count=1)
                sections.append('## Item ZIP '+label+'\n\n'+data)
            except Exception as error:
                issues.append(label+' — leitura falhou ('+type(error).__name__+').')
            finally:
                target.unlink(missing_ok=True)
    if not entries:
        issues.append('ZIP vazio.')
    title = f'# {path.name}\n\nItens com texto — {len(sections)} de {len(entries)}'
    if issues or len(sections)!=len(entries):
        title += '\n\n## Pendências do ZIP\n\n'+'\n'.join('- '+s for s in issues)
    return '\n\n'.join([title,*sections,'---',footer])+'\n'
