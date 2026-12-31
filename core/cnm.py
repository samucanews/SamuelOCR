"""CNJ, Código Nacional de Normas, art. 330. Conferência local por página."""
import re
from collections import defaultdict
from dataclasses import dataclass
import unicodedata

LABEL = r'\b(?:CNM|C[ÓO]DIGO NACIONAL DE MATR[IÍ]CULA)(?=\b|[0-9])'
PREFIX = LABEL + r'[ \t:–-]*(?:N[º°O.]?\s*)?\s*'
STRICT = r'[0-9]{6}\s*\.\s*[23]\s*\.\s*[0-9]{7}\s*[-–—]\s*[0-9]{2}'
LOOSE = r'[0-9]{6}[.\s]*[0-9][.\s]*[0-9]{7}[\s–—-]*[0-9]{2}'
CODE = re.compile(r'(?<!\w)(?:'+PREFIX+LOOSE+'|'+STRICT+r')(?!\w)',re.I)
HEADER = re.compile(
    r'^[ \t]*MATR[IÍ]CULA[ \t:]*?(?:N[º°O.]?\.?[ \t]*)?'
    r'([0-9]{1,3}(?:\.[0-9]{3}){1,2}|[0-9]{1,7})(?=[ \t]*(?:LIVRO\b|DATA\b|$))'
    r'(?:[ \t]*LIVRO[ \t]*(?:N[º°O.]?\.?[ \t]*)?([23])\b)?',re.I|re.M)

NUMBER = r'(?:[0-9]{1,3}(?:\.[0-9]{3}){1,2}|[0-9]{1,7})'
TABLE = re.compile(r'(?im)^[ \t|–—-]*MATR[IÍ]CULA[ \t|–—-]+IM[ÓO]VEL\b[^\n]{0,70}$')


def table_headers(text):
    """A primeira coluna da ficha antiga divide a linha com lote, quadra e seção."""
    for title in TABLE.finditer(text):
        rows = [line.strip(' \t|') for line in text[title.end():].splitlines()[:9] if line.strip()]
        for pos, row in enumerate(rows[:6]):
            if re.search(r'(?i)\b(?:PROPRIET[ÁA]RIO|PROTOCOLO|CARACTER[IÍ]STICOS)\b', row):
                break
            columns = re.fullmatch(rf'({NUMBER})[ \t|]+LOTE[ \t|]+QUADRA[ \t|]+SE[CÇ][AÃ]O(?:[ \t|]+[0-9]+)?',row,re.I)
            if columns:
                yield columns[1]
                break
            match = re.fullmatch(rf'({NUMBER})(?:[ \t|]+[0-9]{{1,5}}){{2,4}}', row)
            if match and pos+1 < len(rows) and re.search(r'(?i)\bLOTE\s+QUADRA\b', rows[pos+1]):
                yield match[1]
                break


def layout_readings(parts):
    for index, text in enumerate(parts):
        engine = 'principal'
        if index % 2:
            name = re.search(r'Apple Vision|RapidOCR|Tesseract', text[:120])
            engine = 'alternativa' + (' de '+name[0] if name else '')
        if index % 2 and text.startswith('<summary>Colunas da ficha'):
            for number, _ in HEADER.findall(text):
                yield number, engine
        for number in table_headers(text):
            yield number, engine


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
    header: str = ""
    reading: str = ""
    header_note: str = ""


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
    if 0 not in codes[code]:
        return PageCheck(codes, warnings)
    headers = HEADER.findall(main)
    layout = list(layout_readings(parts))
    candidates = [(n, 'principal') for n, _ in headers] + layout
    if not candidates:
        return PageCheck(codes, warnings)
    numbers = {int(n.replace('.', '')) for n, _ in candidates}
    books = {b for _, b in headers if b}
    if len(numbers)>1 or len(books)>1:
        note = 'Cabeçalhos divergentes. Confira a matrícula e o livro.'
        return PageCheck(codes, warnings, note, header_note=note)
    number, reading = min(candidates, key=lambda item: item[1] != 'principal')
    note = ''
    if reading != 'principal':
        note = f'Matrícula {number} no cabeçalho somente em leitura {reading}. Confira no original.'
    differences = []
    if int(code[7:14]) not in numbers:
        differences.append(f'matrícula {code[7:14]} no CNM e {next(iter(numbers))} no cabeçalho')
    if books and code[6] not in books:
        differences.append(f'livro {code[6]} no CNM e {next(iter(books))} no cabeçalho')
    if differences:
        status = 'Divergência com o cabeçalho impresso — ' + ' e '.join(differences) + '. Confira a ficha.'
        if reading != 'principal':
            note = f'Possível divergência em leitura {reading} — ' + ', '.join(differences) + '. Confira a ficha.'
            return PageCheck(codes, warnings, note, header_note=note)
        return PageCheck(codes, warnings, status, conflict=True)
    status = ('Matrícula e livro conferem' if books else 'Matrícula confere')+' com o cabeçalho impresso.'
    if note:
        status = f'Matrícula {number} no cabeçalho e {code[7:14]} no CNM. Leitura {reading} compatível. Confira no original.'
    else:
        status += f' Matrícula {number} no cabeçalho e {code[7:14]} no CNM.'
    return PageCheck(codes, warnings, status, header=number, reading=reading, header_note=note)


def report(raw, alerts=None):
    pages = re.split(r'(?m)^## Página ([0-9]+)[ \t]*$',raw)
    grouped = defaultdict(list)
    warnings = []
    for page,body in [('1',pages[0]),*zip(pages[1::2],pages[2::2])]:
        check = check_page(body)
        warnings.extend(f'- Página {page} — {note}' for note in check.warnings)
        if check.header_note and alerts is not None:
            alerts.append(f'CNM · página {page} — {check.header_note}')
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


# A serventia citada junto à matrícula é a de imóveis, não o tabelionato de notas.
OFFICE = (r'\b(\d{1,3})\s*[º°]\s*(?:OF[IÍ]CIO\s+DE\s+)?REGISTRO\s+DE\s+IM[ÓO]VEIS'
          r'\s+(?:DA\s+COMARCA\s+)?DE\s+([A-ZÀ-Ü][A-ZÀ-Ü \t\']{1,60}?)'
          r'(?:\s*[-–—/]\s*([A-Z]{2})\b|(?=[.,;|\n]|$))')
REGISTRY = re.compile(r'^[ \t|(]*(?:OF[IÍ]CIO DO\s+)?' + OFFICE, re.I | re.M)
DEED = re.compile(rf'\bMATR[IÍ]CULA\s+(?:N[º°O.]?\.?\s*)?({NUMBER})\s+'
                  rf'(?:DO\s+)?(?:CART[ÓO]RIO\s+DO\s+)?{OFFICE}', re.I)


def office_key(office, city, state):
    city = ' '.join(city.upper().split())
    key = ''.join(c for c in unicodedata.normalize('NFD', city) if not unicodedata.combining(c))
    return int(office), key, state.upper()


class PropertyLinks:
    """Relaciona apenas referências qualificadas pelo registro imobiliário."""
    def __init__(self):
        self.deeds = set()
        self.mentions = set()
        self.sheets = set()

    def collect(self, ref, body, check, *, deed=False):
        file, page = ref
        document = (file, page.partition(' · ZIP ')[2])
        if deed or re.search(r'(?im)^[ \t]*ESCRITURA\s+P[ÚU]BLICA\b', body):
            self.deeds.add(document)
        for number, office, city, state in DEED.findall(' '.join(body.split())):
            key = office_key(office, city, state)
            self.mentions.add((document, ref, number, key, ' '.join(city.split())))
        if not check.header:
            return
        code = next(iter(check.codes))
        if code[6] != '2' or dv(code[:14]) != code[-2:]:
            return
        offices = {office_key(*fields) for fields in REGISTRY.findall(body)}
        if len({fields[:2] for fields in offices}) != 1:
            return
        states = {fields[2] for fields in offices if fields[2]}
        if len(states)>1:
            return
        office, city, _ = next(iter(offices))
        self.sheets.add((document, ref, code, (office, city, next(iter(states), '')),
                         check.header, check.reading))

    def render(self, source, linked, alerts):
        rows = []
        sheets = sorted(self.sheets)
        for document, ref, number, key, city in sorted(self.mentions):
            if document not in self.deeds:
                continue
            matches = []
            for other, origin, code, registry, header, reading in sheets:
                if document == other or key[:2] != registry[:2]:
                    continue
                if key[2] and registry[2] and key[2] != registry[2]:
                    continue
                if int(number.replace('.', '')) == int(code[7:14]):
                    matches.append((origin, code, header, reading))
            if len({code for _, code, _, _ in matches}) > 1:
                alerts.append(f'- {source(ref)} — matrícula {number} associada a vários CNMs possíveis. Confira as serventias.')
                continue
            for origin, code, header, reading in matches:
                linked.update((ref[0], origin[0]))
                formatted = f'{code[:6]}.{code[6]}.{code[7:14]}-{code[14:]}'
                rows.append(f'- [COINCIDENTE] Escritura · {source(ref)} — matrícula {number} · '
                            f'{key[0]}º Registro de Imóveis de {city}. '
                            f'Ficha · {source(origin)} — matrícula {header} no cabeçalho '
                            f'(leitura {reading}) e CNM `{formatted}`. '
                            'Confira o vínculo nos originais.')
        return rows
