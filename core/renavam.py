"""Conferência local por página. Ver docs/Calculos/Guia-RENAVAM.md."""
from collections import defaultdict
from dataclasses import dataclass
import re
import veiculos
from quality import norm

SECTION = 'Conferência de RENAVAM'
LIMIT = ('O cálculo verifica apenas o dígito. Não confirma a leitura, a autenticidade '
         'ou o cadastro do veículo. Confira as fontes no original.')
_LABEL = re.compile(r'\bRENAVAM\b',re.I)
_OTHER = re.compile(r'\b(?:CPF|CNPJ|TELEFONE|CELULAR|CONTATO|WHATSAPP|CHASSI|MOTOR|PROTOCOLO|CODIGO DE BARRAS|NUMERO DO CRV|VALOR|CONTA|CNH|CEP|SAC)\b')
# Grupos da linha de arrecadação podem ocupar a mesma linha que o cabeçalho.
_BLOCK = r'[0-9]{4}[ \t]?[0-9]{7}[ \t-]+[0-9Oo]'
_PAYMENT = re.compile(r'(?<!\d)'+_BLOCK+r'(?:[ \t]+'+_BLOCK+r')+(?!\d)')
_NUMBER = re.compile(
    r'(?<![\w/])(?:[0-9]{3}(?:[. ][0-9]{3}){2}[. ][0-9]-[0-9]|'
    r'[0-9]{9}[- ][0-9]{2}|[0-9]{2,3}(?:[. ][0-9]{3}){2}[- ][0-9]{1,2}|'
    r'[0-9]{3}(?:[. ][0-9]{3}){2}|[0-9]{8,10}-[0-9]|[0-9]{9,11})(?![\w/]|[.-][0-9])')
_ALT = re.compile(r'<details\b[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>',re.I|re.S)


def dv(base):
    """Recebe somente os 8 ou 10 dígitos anteriores ao verificador."""
    if not re.fullmatch(r'(?:[0-9]{8}|[0-9]{10})',base):
        raise ValueError('Base de RENAVAM incompleta')
    total = sum(int(digit)*(2+i%8) for i,digit in enumerate(reversed(base)))
    rest = total % 11
    return '0' if rest<2 else str(11-rest)


def valid(number):
    return (bool(re.fullmatch(r'(?:[0-9]{9}|[0-9]{11})',number)) and
            len(set(number))>1 and dv(number[:-1])==number[-1])


def _scan(text):
    """Localiza ocorrências, nunca exclui outro campo só por ter o mesmo valor."""
    remaining = 0
    for index,line in enumerate(text.splitlines(),1):
        clean = _PAYMENT.sub(lambda m:' '*len(m[0]),line)
        if re.search(r'<(?:/)?details\b|^## Página ',line,re.I):
            remaining = 0
        start = 0
        found = []
        for label in list(_LABEL.finditer(clean))+[None]:
            end = label.start() if label else len(clean)
            if remaining:
                segment = clean[start:end]
                # Um código de segurança pode ter o mesmo comprimento do RENAVAM.
                other = min(filter(None,(_OTHER.search(norm(segment)),
                                         veiculos.SECURITY_LABEL.search(segment))),
                            key=lambda m:m.start(),default=None)
                if other:
                    segment = segment[:other.start()]
                token = _NUMBER.search(segment)
                if token and _NUMBER.search(segment,token.end()):
                    # Várias colunas numéricas sem separação segura.
                    remaining = 0
                elif token:
                    left = start+token.start()
                    right = start+token.end()
                    found.append((left,right))
                    remaining = 0
                elif other or re.search(r'[0-9]{6,}',segment):
                    remaining = 0
                elif segment.strip():
                    remaining -= 1
            if label:
                prefix = clean[start:label.start()]
                start = label.end()
                remaining = 4
                if re.search(r'\b(?:CPF|CNPJ)\b',norm(prefix)) and not _NUMBER.search(prefix):
                    remaining = 0
        yield index,clean,found


def for_cpf(text):
    """Mascaramento restrito à cópia de trabalho do detector de CPF."""
    if not re.search(r'\b(?:RENAVAM|DPVAT)\b',text,re.I):
        return text
    lines = []
    for _,line,spans in _scan(text):
        for start,end in spans:
            line = line[:start]+' '*(end-start)+line[end:]
        lines.append(line)
    return '\n'.join(lines)


@dataclass(frozen=True)
class Reading:
    original: str
    source: str

    @property
    def number(self):
        return re.sub(r'\D','',self.original)


def readings(raw):
    parts = [('principal',_ALT.sub('',raw))]
    for i,(title,text) in enumerate(_ALT.findall(raw),1):
        name = next((s for s in ('Tesseract','Apple Vision','RapidOCR','PDF') if s in title),'OCR')
        if title.startswith('Recorte veicular · RENAVAM · '):
            name='recorte veicular · '+title.split(' · ',2)[-1]
        parts.append((f'alternativa {i} ({name})',text))
    for source,text in parts:
        if not _LABEL.search(text):
            continue
        for index,line,spans in _scan(text.strip()):
            for start,end in spans:
                yield Reading(line[start:end],f'{source}, linha {index}')


def check(raw,location):
    """Separa valores por página. Compara apenas duas variantes próximas."""
    groups = defaultdict(list)
    for item in readings(raw):
        n = item.number
        key = n.zfill(11) if len(n)==9 and len(set(n))>1 else n
        groups[key].append(item)
    rows = []
    complete = []
    compatible = set()
    for key,items in groups.items():
        original = ', '.join(dict.fromkeys(f'`{r.original}`' for r in items))
        sources = ' / '.join(r.source for r in items)
        number = items[0].number
        if len(key)!=11 or len(set(number))==1:
            status = 'formato inconclusivo, sem cálculo'
        else:
            complete.append(key)
            expected = dv(number[:-1])
            if valid(number):
                compatible.add(key)
                status = f'DV compatível ({expected})'
            else:
                status = f'DV incompatível (lido {number[-1]}, calculado {expected})'
        rows.append(f'- {location} · RENAVAM {original} — {status}. Fonte — {sources}.')
    conflict = warning = ''
    if len(complete)==2:
        a,b = complete
        positions = [str(i) for i,(x,y) in enumerate(zip(a,b),1) if x!=y]
        if len(positions)<=2:
            where = 'na posição' if len(positions)==1 else 'nas posições'
            conflict = (f'- {location} · RENAVAM — leituras diferentes {where} '
                        +' e '.join(positions)+' do formato de 11 dígitos. Confira no original.')
    if not conflict and groups and (len(groups)>1 or not compatible):
        warning = f'- {location} · RENAVAM — confira as leituras e os respectivos campos no original.'
    elif not conflict and groups and not any(r.source.startswith('principal') for items in groups.values() for r in items):
        warning = f'- {location} · RENAVAM somente em leitura alternativa. Confira no original.'
    return rows,conflict,warning,compatible


def report(raw):
    parts = re.split(r'(?m)^## Página (\d+)[ \t]*$',raw)
    pages = zip(parts[1::2],parts[2::2]) if len(parts)>1 else [('1',raw)]
    out = []
    for page,text in pages:
        rows,conflict,warning,_ = check(text,'Página '+page)
        out.extend(rows)
        if conflict or warning:
            out.append(conflict or warning)
    return '## '+SECTION+'\n\n'+'\n'.join(out)+'\n\n> '+LIMIT+'\n\n' if out else ''
