"""CNJ, Código Nacional de Normas, art. 330. Conferência local por página."""
import re
from collections import defaultdict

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

def report(raw):
    pages = re.split(r'(?m)^## Página ([0-9]+)[ \t]*$',raw)
    grouped = defaultdict(list)
    warnings = []
    for page,body in [('1',pages[0]),*zip(pages[1::2],pages[2::2])]:
        parts = re.split(r'<details\b[^>]*>(.*?)</details>',body,flags=re.I|re.S)
        main = '\n'.join(parts[::2])
        codes = defaultdict(set)
        for i,part in enumerate(parts):
            for match in CODE.finditer(part):
                codes[re.sub('[^0-9]','',match[0])].add(i%2)
        prefix = f'- Página {page} — '
        if re.search(PREFIX+r'(?=[0-9])',CODE.sub(' ',main),re.I):
            warnings.append(prefix+'CNM incompleto ou fora do padrão. Confira o original.')
        headers = {(int(n.replace('.','')),book) for n,book in HEADER.findall(main)}
        if len(codes)>1:
            warnings.append(prefix+'CNMs distintos ou leituras divergentes. Confira cada ficha separadamente.')
        for code, sources in codes.items():
            if 0 not in sources:
                warnings.append(prefix+'CNM '+code+' somente em leitura alternativa. Conferir.')
            if len(codes)==1 and 0 in sources and headers:
                numbers = {n for n,_ in headers}
                books = {b for _,b in headers if b}
                if len(numbers)>1 or len(books)>1:
                    status = 'Cabeçalhos divergentes. Confira a matrícula e o livro.'
                elif int(code[7:14]) not in numbers or (books and code[6] not in books):
                    status = 'Divergência com o cabeçalho impresso. Confira a matrícula e o livro.'
                else:
                    status = ('Matrícula e livro conferem' if books else 'Matrícula confere')+' com o cabeçalho impresso.'
            else:
                status = 'Sem cruzamento seguro com o cabeçalho nesta página.'
            grouped[code].append((page,status))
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
