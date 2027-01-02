"""Contas de energia. Recebe a leitura principal normalizada, sem usar o nome do PDF."""
from dataclasses import dataclass
import re

KIND = 'Conta de energia'
MONTHS = 'JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ'.split()
REFERENCE = re.compile(r'\b(?:REFERENTE\s*A|REFERENCIA|COMPETENCIA|MES DE CONSUMO)\b')
PERIOD = re.compile(r'(?<![\d/.-])\b('+'|'.join(MONTHS)+r'|0?[1-9]|1[0-2])\s*(?:[/.-]|(?<=[A-Z])I)\s*((?:19|20)\d{2})\b')
HEADING = re.compile(r'\b(?:(?:CONTA|FATURA|NOTA FISCAL) DE (?:ENERGIA|LUZ)|NF3E|DANF3E)\b')
UNIT = re.compile(r'\b(SALA|SL|SA|LOJA|LJ|APTO|APT|AP|CASA)\.?\s*(\d{1,5}[A-Z]?)\b')
LABELS = {'SALA':'Sala','SL':'Sala','SA':'Sala','LOJA':'Loja','LJ':'Loja',
          'APTO':'Apto','APT':'Apto','AP':'Apto','CASA':'Casa'}
STREET = re.compile(r'^(RUA|R|AVENIDA|AV|ALAMEDA|TRAVESSA)\.?\s+([A-Z][A-Z ]{1,40}?)\s*,?\s+(?:N[º°O.]?\s*)?(\d{1,6})\b')
PROVIDERS = re.compile(r'\b(CEMIG|ENEL|CPFL|COPEL|EQUATORIAL|ENERGISA|NEOENERGIA|CELESC|LIGHT)\b')


@dataclass(frozen=True)
class Bill:
    provider: str
    period: str
    address: str
    unit: str

    def context(self):
        return ' · '.join(filter(None,(self.provider,self.period,self.address,self.unit))) or KIND


def unique(values):
    values=set(values)
    return values.pop() if len(values)==1 else ''


def page(text):
    top=text[:1600]
    if 'ENERGIA' not in top and 'KWH' not in top and 'LUZ' not in top and 'F3E' not in top:
        return None
    # Uma referência a outra conta no corpo não deve mudar o tipo do documento.
    if re.search(r'(?m)^(?:CONTRATO|COMPROVANTE DE PAGAMENTO|RECIBO|PROPOSTA)\b',top[:260]):
        return None
    ref=REFERENCE.search(top)
    if not ref and 'KWH' in text[:3500]:
        ref=re.search(r'\bVENCIMENTO\b',top[:800])
    explicit=HEADING.search(top[:450])
    if not explicit and not (ref and 'KWH' in text[:3500] and 'INSTALACAO' in top
                             and 'VENCIMENTO' in top and 'VALOR A PAGAR' in top):
        return None
    if not ref:
        return None
    provider=unique(PROVIDERS.findall(top[:360]))
    if not provider:
        provider=unique(re.findall(r'(?m)^(?:CONCESSIONARIA|DISTRIBUIDORA)\s*[:—]\s*([A-Z]{3,16})\s*$',top))
    window='\n'.join(top[ref.end():].splitlines()[:3])[:230]
    window=re.split(r'HISTORICO|DEBITOS ANTERIORES|COBRANCA DA CONTA',window)[0]
    periods=[]
    for month,year in PERIOD.findall(window):
        number=int(month) if month.isdigit() else MONTHS.index(month)+1
        periods.append(f'{year}-{number:02d}')
    period=unique(periods)
    # Ignorar o endereço da distribuidora e as referências de atendimento.
    block=top[ref.start():ref.start()+500]
    block=re.split(r'CHAVE DE ACESSO|VALORES FATURADOS|HISTORICO',block)[0]
    locations=set()
    for line in block.splitlines():
        line=re.sub(r'^(?:ENDERECO (?:DA INSTALACAO|DE CONSUMO)|UNIDADE CONSUMIDORA)\s*[:—]?\s*','',line.strip(' |'))
        line=re.sub(r'^RUA(?=[A-Z]{2})','RUA ',line)
        street=STREET.match(line)
        if not street:
            continue
        road,name,number=street.groups()
        road={'R':'RUA','AV':'AVENIDA'}.get(road,road)
        address=f'{road.title()} {name.title()}, {number}'
        units=UNIT.findall(line[street.end():].strip()[:30])
        unit=unique(f'{LABELS[label]} {value}' for label,value in units)
        locations.add((address,unit))
    address,unit=next(iter(locations)) if len(locations)==1 else ('','')
    return Bill(provider,period,address,unit)


@dataclass(frozen=True)
class Bundle:
    bills: tuple[Bill,...]

    def title(self,level,*,files=0):
        parts=['Contas de energia' if files or len(self.bills)>1 else KIND]
        if level!='discreto':
            provider=unique(b.provider for b in self.bills)
            if provider:
                parts.append(provider)
            periods=sorted({b.period for b in self.bills})
            if '' not in periods and len(periods)<=2:
                parts.append(' e '.join(periods))
        if level=='detalhado':
            address=unique(b.address for b in self.bills)
            if address:
                parts.append(address)
                units=list(dict.fromkeys(b.unit for b in self.bills))
                if '' not in units and len(units)<=4:
                    parts.append(' e '.join(units) if len(units)<3 else ', '.join(units[:-1])+' e '+units[-1])
        suffix=f' - {files} arquivos' if files else ''
        if files and level=='descritivo' and len(' - '.join(parts)+suffix)>50:
            suffix=''
        limit=120 if level=='detalhado' else 50
        while len(' - '.join(parts)+suffix)>limit:
            parts.pop()
        return ' - '.join(parts)+suffix


def read(text):
    if not HEADING.search(text[:450]) and 'KWH' not in text[:3500]:
        return None
    pages=re.split(r'(?m)^## PAGINA \d+ *$',text)
    if len(pages)>1 and not pages[0].strip():
        pages=pages[1:]
    bills=[]
    for body in pages:
        bill=page(body)
        if not bill:
            return None
        bills.append(bill)
    return Bundle(tuple(bills)) if bills else None
