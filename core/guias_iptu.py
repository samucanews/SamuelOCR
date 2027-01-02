"""Nomes de guias a partir da transcrição e da conferência já calculada."""
from dataclasses import dataclass
import re

import iptu_bh
import leituras_imoveis
import matricula


# Só rótulos do imóvel. Nunca inferir a inscrição a partir da guia ou do CPF.
CADASTRO=re.compile(
    r'(?im)^[ \t]*(?:[íi]ndice cadastral|[íi]ndice (?:de|do) iptu|'
    r'(?:inscri[çc][ãa]o|inscr\.?) (?:imobili[áa]ria|imob\.?|cadastral|do im[óo]vel)|'
    r'cadastro (?:imobili[áa]rio|do im[óo]vel)|c[óo]digo do im[óo]vel)'
    r'(?!\w)[ \t]*(?:n[.º°o]+[ \t]*)?[:=—–-]?[ \t]*(?:\r?\n[ \t]*)?'
    r'([0-9A-Z][0-9A-Z./ \t-]{2,60}?)(?=[ \t]*(?:$|\||;|(?:CPF|CNPJ|Exerc[íi]cio|Vencimento)\b))')


COLUMN = re.compile(
    r'(?P<index>INDICE CADASTRAL|INSCRICAO (?:IMOBILIARIA|CADASTRAL)|CADASTRO IMOBILIARIO|CODIGO DO IMOVEL)'
    r'|(?P<issue>(?:(?:NUMERO|N[º°.]+) (?:DO )?)?LANCAMENTO)|(?P<guide>(?:(?:NUMERO|N[º°.]+) (?:DA )?)?GUIA)'
    r'|(?P<year>EXERCICIO)|(?P<due>(?:DATA (?:DE )?)?VENCIMENTO)|(?P<amount>VALOR(?: A PAGAR)?)')
YEAR = re.compile(r'\b(?:EXERCICIO(?: DE)?|IPTU)\s*[:/–-]?\s*((?:19|20)\d{2})\b')
NUMBER = re.compile(r'[A-Z0-9]+(?:[./-][A-Z0-9]+)*')
UNIT = re.compile(r'\b(APARTAMENTO|APTO|SALA|CASA|LOJA|UNIDADE|BLOCO|VAGA)\.?\s*(?:N[º°.]*\s*)?(\d{1,6}[A-Z]?)\b',re.I)
DATE = re.compile(r'\d{1,2}[./-]\d{1,2}[./-]\d{2,4}')
SECTION = '## Conferência de índice cadastral'


def compact(value):
    return re.sub(r'[ ./-]','',value.upper())


def valid(value):
    return (4<=len(value)<=32 and NUMBER.fullmatch(value) and re.search('[1-9]',value)
            and not re.search('[A-Z]{3}',value) and len(re.findall('[0-9]',value))>=4
            and not re.fullmatch(r'\d{3}\.\d{3}\.\d{3}-\d{2}|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}',value))


def any_label(line):
    return ('INDICE' in line or 'INSCRICAO' in line or 'CADASTRO' in line or 'CODIGO' in line)


def columns(lines):
    """Alinhar por rótulo e posição, descartando linhas de largura ambígua."""
    for pos,line in enumerate(lines[:-1]):
        if not any_label(line):
            continue
        # Com separadores explícitos, colunas desconhecidas mantêm a posição.
        values=lines[pos+1]
        headers=re.split(r'\s*\|\s*' if '|' in line else r'\s{2,}',line.strip('| '))
        cells=re.split(r'\s*\|\s*' if '|' in values else r'\s{2,}',values.strip('| '))
        if len(headers)==len(cells)>1:
            roles=[m.lastgroup if (m:=COLUMN.fullmatch(h.rstrip(':'))) else None for h in headers]
            if 'index' in roles and len(set(roles)-{None})==sum(bool(r) for r in roles):
                row={r:v for r,v in zip(roles,cells) if r}
                if 'due' not in row or DATE.fullmatch(row['due']):
                    yield row
                continue
        line=' '.join(line.split())
        labels=[m.lastgroup for m in COLUMN.finditer(line)]
        if 'index' not in labels or len(set(labels))!=len(labels) or len(labels)<2:
            continue
        if COLUMN.sub('',line).strip(' |:'):
            continue
        if '|' in values:
            cells=[v.strip() for v in values.strip('|').split('|')]
        else:
            cells=values.split()
            if len(cells)>len(labels):
                at=labels.index('index')
                stop=at+len(cells)-len(labels)+1
                candidate=' '.join(cells[at:stop])
                if not iptu_bh.INDEX.fullmatch(candidate):
                    continue
                cells[at:stop]=[candidate]
        if len(cells)==len(labels):
            row=dict(zip(labels,cells))
            if 'due' in row and not DATE.fullmatch(row['due']):
                continue
            yield row


@dataclass(frozen=True)
class Guide:
    index: str=''
    year: str=''
    address: str=''
    unit: str=''
    number: str=''
    issue: str=''
    table: bool=False
    issuer: str=""

    def title(self,level,distinguish=False):
        if level=='discreto':
            return 'IPTU'
        if not self.index:
            return 'IPTU - '+self.year if self.year else 'IPTU'
        name='IPTU '+self.index
        suffix=' - Guia '+self.number if distinguish and self.number else ''
        if level=='descritivo':
            return name+suffix if len(name+suffix)<=50 else name
        if self.year:
            name=('IPTU '+self.year+' - '+self.index if self.table else name+' - '+self.year)
        for part in (self.address,self.unit,self.issuer if not self.address else ""):
            if part and len(name)+3+len(part)+len(suffix)<=matricula.LIMIT:
                name+=' - '+part
        return name+suffix


def location(text,lines,confirmed):
    explicit=re.findall(r'(?im)^[ \t]*(?:Endere[çc]o|Localiza[çc][ãa]o) do im[óo]vel[ \t]*[:—]?[ \t]*(?:\r?\n)?([^\n]+)',text)
    if explicit:
        candidates=set(v.strip() for v in explicit)
    elif confirmed and not re.search(r'CORRESPONDENCIA|ENDERECO (?:DE ENTREGA|DO CONTRIBUINTE|DO TITULAR)',lines):
        candidates=set(re.findall(r'(?im)^Endere[çc]o: *(.+)',text))
    else:
        return '',''
    if len(candidates)!=1:
        return '',''
    address=candidates.pop()
    pairs=matricula.AFTER.findall(address)
    if len(pairs)!=1 or re.search(r'(?i)\b(?:cpf|cnpj|titular|contribuinte|residente|proprietário)\b|\d{6}',address.split(',')[0]):
        return '',''
    street,num=pairs[0]
    units=UNIT.findall(address)
    if not explicit:
        types=set(re.findall(r'(?m)^TIPO DO IMOVEL: *(\w+)',lines))
        if len(units)!=1 or types!={units[0][0].upper()}:
            return '',''
        street=street.title()
    unit=' '.join([units[0][0].title(),units[0][1]]) if len(units)==1 else ''
    return street+', '+num,unit


def read(text,head='',upper=None):
    if upper is None:
        upper=leituras_imoveis.key(text).upper()
    extra=leituras_imoveis.iptu_rows(text) if 'DADOS DO IMOVEL' in upper else []
    if extra:
        text+='\n'+'\n'.join(extra)
        upper+='\n'+leituras_imoveis.key('\n'.join(extra)).upper()
    single=text.count('## Página ')<2
    lines=[s.strip() for s in upper.splitlines() if s.strip()]
    years=set(YEAR.findall(upper))
    values={}
    for match in CADASTRO.finditer(text):
        value=matricula.compact(match[1]).upper()
        if COLUMN.fullmatch(value):
            continue
        if not valid(value):
            return Guide(issue='inscrição inválida ou incompleta')
        values.setdefault(compact(value),value.replace('/','-'))
    section=head.partition(SECTION)[2].split('\n## ')[0]
    checked=set(re.findall(r'Para copiar após conferência — `([0-9A-Z]+)`',section))
    if 'Somente em leitura complementar' in section or 'Possível divergência' in section or 'Leitura incerta' in section:
        return Guide(issue='leituras cadastrais divergentes ou incertas')
    numbers=set()
    table=False
    for row in columns(lines):
        value=row['index']
        if not valid(value.replace(' ','')):
            return Guide(issue='inscrição inválida ou incompleta')
        table=True
        values[compact(value)]=value.replace('/','-')
        if 'year' in row and re.fullmatch(r'(19|20)\d{2}',row['year']):
            years.add(row['year'])
        number=row.get('guide','')
        if valid(number):
            numbers.add(number.replace('/','-'))
    identifiers={compact(v) for v in re.findall(r'(?m)^IDENTIFICADOR: *([0-9A-Z .-]+?)(?= +\d{2}/\d{2}/\d{4}|$)',upper)}
    if not values and len(checked)==1 and checked==identifiers and 'INDICE CADASTRAL' in upper:
        value=next(iter(checked))
        if valid(value):
            values[value]=value
    if len(set(values)|checked)>1 or (table and identifiers and identifiers!=set(values)):
        return Guide(issue='inscrições divergentes')
    year=next(iter(years)) if len(years)==1 else ''
    if not values:
        return Guide(year=year if single else '',issue='inscrição não localizada')
    index=next(iter(values.values()))
    confirmed=table and (checked==set(values) or identifiers==set(values))
    address,unit=location(text,upper,confirmed) if single else ('','')
    number=next(iter(numbers)) if len(numbers)==1 and single else ''
    issue='exercícios divergentes' if len(years)>1 else ('números de guia divergentes' if len(numbers)>1 else '')
    issuer=''
    if confirmed and single and not address:
        cities=set(re.findall(r'(?m)Município emissor — ([^\n·]{2,40})$',section))
        if len(cities)==1:
            city=cities.pop().strip()
            if re.fullmatch(r"[^\W\d_]+(?:[ '-][^\W\d_]+)*",city):
                issuer=city
                states=set(re.findall(r'\b'+re.escape(city.upper())+r'[ -]+([A-Z]{2})$',text.upper(),re.M))
                if len(states)==1:
                    issuer+=' '+states.pop()
    return Guide(index,year,address,unit,number,issue,table,issuer)


def consolidated(guides,level):
    if level=='discreto':
        return '00 - Markdown Inteligente - IPTU.md'
    years={g.year for g in guides}
    addresses={g.address for g in guides}
    name='IPTU'
    if len(years)==1 and guides[0].year:
        name+=' '+guides[0].year
    if level=='detalhado' and len(addresses)==1 and guides[0].address and len(guides[0].address)<=60:
        name+=' - '+guides[0].address
    return f'00 - {name} - {len(guides)} guias.md'
