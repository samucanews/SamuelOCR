"""Conferência auxiliar. O texto de entrada permanece intacto."""
import re
import matricula
import leituras_imoveis
import unicodedata
from decimal import Decimal

FIELDS = {
    'Privativa principal': 'privativa principal',
    'Privativa acessória': 'privativa acessoria',
    'Privativa total': 'privativa total|total privativa',
    'Uso comum': '(?:de uso )?comum',
    'Real total': 'real total|total real',
}
NUMBER = r'(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d{1,6})?'
ID = r'\d+(?:\.\d{3})*'
DATE = r'\d{2}/\d{2}/\d{4}'
ENTRY = re.compile(rf'(?m)^[ \t]*(av|r)[. -]+(\d+)[ -]+({ID})(?!\d|\.\d)\.?[ \t]*(?=protocolo\b|\n)', re.I)
TITLES = ('convenção de condomínio','imóvel em construção','baixa de construção',
          'cnd/inss','compra e venda','alienação fiduciária','cancelamento de alienação fiduciária',
          'instituição de condomínio','penhora','hipoteca','habite-se')

def fold(s):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFD',s.lower())
                            if not unicodedata.combining(c)).split())

def fmt(value):
    return format(value, ',f').translate(str.maketrans(',.','.,'))

def areas(text):
    values = {}
    lines = []
    for name, pattern in FIELDS.items():
        hits = re.findall(rf'\barea (?:{pattern})\b *(?:de |[:=\-] *)?({NUMBER}) *(m²|m2|mz|m\^2|m\?|m3|m\*|m)(?![\w³])', text)
        if not hits:
            continue
        numbers = {Decimal(n.replace('.','').replace(',','.')) for n,u in hits}
        if len(hits)>1:
            lines.append(f'- {name} — mais de uma ocorrência. Confira cada unidade no original.')
            continue
        values[name] = numbers.pop()
        units = sorted({u for n,u in hits if u in ('mz','m','m?','m3','m*')})
        note = ' (m² provável, leitura «'+'», «'.join(units)+'». Conferir no original.)' if units else ''
        lines.append(f'- {name} — {fmt(values[name])} m²{note}')
    principal, extra, private, common, total = FIELDS
    for a,b,c in ((principal,extra,private),(private,common,total)):
        if {a,b,c} <= values.keys():
            x,y,z = (values[k] for k in (a,b,c))
            check = 'Soma confere' if x+y==z else f'Divergência com {fmt(z)} m². Conferir no original'
            lines.append(f'- {c} — {fmt(x)} + {fmt(y)} = {fmt(x+y)} m². {check}.')
    return ['### Áreas para conferência','',*lines,''] if lines else []

def report(raw, *, presentation=False):
    main = re.sub(r'<details\b[^>]*>.*?</details>', '\n', raw, flags=re.S|re.I)
    reading = leituras_imoveis.presentation(main,raw) if presentation else ''
    if presentation and not reading:
        rows=leituras_imoveis.iptu_rows(main)
        if rows:
            reading='## IPTU — campos reorganizados para conferência\n\n'+'\n'.join('- '+row for row in rows)+'\n\n'
    entries = list(ENTRY.finditer(main))
    ids = {m.group(3).replace('.','') for m in entries}
    headers = re.findall(rf'(?m)^matricula *(?:n[º°o.]? *)?({ID})\b(?= *(?:livro|data|$))',
                         unicodedata.normalize('NFC',main).lower().replace('í','i'))
    ids.update(h.replace('.','') for h in headers)
    if len(ids)>1:
        return '## Conferência imobiliária\n\nAs leituras indicam números de matrícula diferentes. Confira se há erro de OCR ou fichas distintas antes de associar atos e áreas.\n\n'+reading
    lines = areas(fold(main))
    if not entries and not headers:
        return ('\n'.join(lines)+'\n' if lines else '')+reading
    number = headers[0] if headers else entries[0].group(3)
    out = [f'## Matrícula {number} — conferência auxiliar','',*lines]
    if entries:
        out.extend(['### Atos na ordem da matrícula',''])
    building = None
    for i,m in enumerate(entries):
        block = fold(main[m.end():entries[i+1].start() if i+1<len(entries) else None])
        key = m.group(1).upper()+'-'+m.group(2)
        start = re.sub(rf'^protocolo .{{0,45}}?{DATE}[. ]*','',block)
        title = next((t for t in TITLES if start.startswith(fold(t))),None)
        date = re.search(rf'(?:data d[ao] (?:averbacao|registro)|averbacao:)\s*:? *({DATE})',block)
        label = title.capitalize() if title else 'Conferir descrição no original'
        if title=='cnd/inss':
            label = 'CND/INSS'
            if re.search(r'\b\d{2}\.\d{3},\d{5}/\d{2}-\d{3}\b',block):
                label += ' (conferir pontuação do número no original)'
        out.append(f'- {key} — {label}'+(' · '+date[1] if date else ''))
        if title=='imóvel em construção':
            building = key
        if title=='baixa de construção' and building and 'concedeu a baixa de construcao total' in block:
            out.append(f'  - A {building} descreve a fase de obra. A {key} informa baixa total posterior. Consulte os dois atos.')
            building = None
    return '\n'.join(out)+'\n\n'+reading
