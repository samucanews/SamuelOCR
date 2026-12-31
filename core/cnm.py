"""CNJ, Código Nacional de Normas, art. 330. Conferência local por página."""
import re
from collections import defaultdict
from dataclasses import dataclass

LABEL = r'\b(?:CNM|C[ÓO]DIGO NACIONAL DE MATR[IÍ]CULA)(?=\b|[0-9])'
PREFIX = LABEL + r'[ \t:–-]*(?:N[º°O.]?\s*)?\s*'
STRICT = r'[0-9]{6}\s*\.\s*[23]\s*\.\s*[0-9]{7}\s*[-–—]\s*[0-9]{2}'
LOOSE = r'[0-9]{6}[.\s]*[0-9][.\s]*[0-9]{7}[\s–—-]*[0-9]{2}'
CODE = re.compile(r'(?<!\w)(?:'+PREFIX+LOOSE+'|'+STRICT+r')(?!\w)',re.I)
HEADER = re.compile(
    r'^[ \t]*MATR[IÍ]CULA[ \t:]*?(?:N[º°O.]?\.?[ \t]*)?'
    r'([0-9]{1,3}(?:\.[0-9]{3}){1,2}|[0-9]{1,7})(?=[ \t]*(?:LIVRO\b|DATA\b|$))'
    r'(?:[ \t]*LIVRO[ \t]*(?:N[º°O.]?\.?[ \t]*)?([23])\b)?',re.I|re.M)

def dv(base):
    if not re.fullmatch('[0-9]{14}',base):
        raise ValueError('Base do CNM deve conter 14 dígitos')
    return f'{98 - int(base+"00") % 97:02d}'

@dataclass
class PageCheck:
    codes: dict
    warnings: list
    status: str = 'Sem cruzamento seguro com o cabeçalho nesta página.'
    conflict: bool = False


def check_page(body):
    """Retorna códigos, avisos, comparação e eventual conflito com a ficha."""
    parts = re.split(r'<details\b[^>]*>(.*?)</details>',body,flags=re.I|re.S)
    main = '\n'.join(parts[::2])
    codes = defaultdict(set)
    for i,part in enumerate(parts):
        for match in CODE.finditer(part):
            codes[re.sub('[^0-9]','',match[0])].add(i%2)
    warnings = []
    if re.search(PREFIX+r'(?=[0-9])',CODE.sub(' ',main),re.I):
        warnings.append('CNM incompleto ou fora do padrão. Confira o original.')
    if len(codes)>1:
        warnings.append('CNMs distintos ou leituras divergentes. Confira cada ficha separadamente.')
    for code, sources in codes.items():
        if 0 not in sources:
            warnings.append('CNM '+code+' somente em leitura alternativa. Conferir.')

    if len(codes) != 1:
        return PageCheck(codes, warnings)
    code = next(iter(codes))
    headers = {(int(n.replace('.', '')), book) for n, book in HEADER.findall(main)}
    if 0 not in codes[code] or not headers:
        return PageCheck(codes, warnings)
    numbers = {n for n, _ in headers}
    books = {b for _, b in headers if b}
    if len(numbers)>1 or len(books)>1:
        return PageCheck(codes, warnings, 'Cabeçalhos divergentes. Confira a matrícula e o livro.')
    differences = []
    if int(code[7:14]) not in numbers:
        differences.append(f'matrícula {code[7:14]} no CNM e {next(iter(numbers))} no cabeçalho')
    if books and code[6] not in books:
        differences.append(f'livro {code[6]} no CNM e {next(iter(books))} no cabeçalho')
    if differences:
        status = 'Divergência com o cabeçalho impresso — ' + ' e '.join(differences) + '. Confira a ficha.'
        return PageCheck(codes, warnings, status, conflict=True)
    status = ('Matrícula e livro conferem' if books else 'Matrícula confere')+' com o cabeçalho impresso.'
    return PageCheck(codes, warnings, status)


def report(raw, alerts=None):
    pages = re.split(r'(?m)^## Página ([0-9]+)[ \t]*$',raw)
    grouped = defaultdict(list)
    warnings = []
    for page,body in [('1',pages[0]),*zip(pages[1::2],pages[2::2])]:
        check = check_page(body)
        warnings.extend(f'- Página {page} — {note}' for note in check.warnings)
        if check.conflict and alerts is not None:
            alerts.append(f'CNM · página {page} — confira a divergência com o cabeçalho na seção do CNM.')
        for code in check.codes:
            grouped[code].append((page,check.status))
    if not grouped and not warnings:
        return ''
    lines = ['## Código Nacional de Matrícula (CNM)','']
    for code, checks in grouped.items():
        base,seen = code[:14],code[14:]
        expected = dv(base)
        book = {'2':'Registro Geral','3':'Registro Auxiliar'}.get(code[6],'fora do padrão, conferir')
        lines.extend([f'- CNM — `{code[:6]}.{code[6]}.{code[7:14]}-{seen}`',
                      f'  - CNS — `{code[:6]}`',
                      f'  - Livro — {code[6]} ({book})',
                      f'  - Matrícula — `{code[7:14]}`'])
        if seen!=expected:
            lines.append(f'  - Dígitos divergentes. Lidos {seen}, calculados {expected}. Confira o código inteiro.')
        else:
            lines.append(f'  - Dígitos {seen} compatíveis pelo módulo 97.')
        for page,status in checks:
            lines.append(f'  - Página {page} — {status}')
    return '\n'.join(lines+warnings+['','> Conferência local. A autenticidade e a situação da matrícula exigem consulta à fonte oficial.','',''])
