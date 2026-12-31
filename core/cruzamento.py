"""Evidências locais por fonte. Nenhuma identidade é inferida pelo nome sozinho."""
import re
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from quality import norm
import cnpjcheck
import registro_civil

MONEY = r'(?:[0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+),[0-9]{2}'
NAME = r"[A-ZÀ-Ü'’-]+(?: [A-ZÀ-Ü'’-]+){1,13}"


def amount(value):
    return Decimal(value.replace('.','').replace(',','.'))


def rg(body):
    t = norm(body)
    if 'IDENTIDADE' not in t or 'HABILITA' in t:
        return {}
    fields = {}
    for label,pattern in [
        ('RG',r'REGISTRO(?: GERAL)?\s+([A-Z]{1,2}[- .]?[0-9.]{5,15})'),
        ('Expedição',r'DATA DE\s+(?:EXPEDICAO\s+)?(\d\d/\d\d/\d{4})'),
        ('Nascimento',r'\b[A-Z ]+-[A-Z]{2}\s+(\d{1,2}/\d{1,2}/\d{4})'),
        ('Casamento',r'CAS\.\s*(LV[-. ]*\d+[A-Z]?\s+FL[-. ]*\d+[VF]?)')]:
        m = re.search(pattern,t)
        if m:
            fields[label]=m[1]
    if 'RG' not in fields:
        return {}
    m = re.search(r'(?m)^(?:EXPEDICAO|NOME)\s*\n('+NAME+r')\s*$',t)
    if m:
        fields['Nome']=m[1]
    father=re.search(r'(?m)^(?:EXPEDICAO|NOME) *\n'+NAME+r' *\n(?:FILIACAO *\n)?('+NAME+r') *$',t)
    mother=re.search(r'(?m)CARTEIRA DE IDENTIDADE +('+NAME+r') *$',t)
    if father and mother and not re.search('NATURALIDADE|REPUBLICA|NASCIMENTO',father[1]):
        fields['Filiação a conferir']=father[1]+' / '+mother[1]
    return fields


def clean_value(value):
    return ' '.join(value.replace('**','').strip(' *`').split())


def associations(body, summary, ids, attrs):
    """Priorizar pares explícitos. Uma página com vários titulares exige âncora local."""
    pairs = set()
    text = '\n'.join(' '.join(l.split()) for l in body.splitlines())
    # Pares adjacentes com rótulo explícito em fichas com vários titulares.
    for m in re.finditer(r'(?im)^Nome *[:—-] *('+NAME+r')\nCPF *[:—-] *(\d{3}\.?\d{3}\.?\d{3}-?\d{2})$',text):
        key=('CPF',re.sub(r'\D','',m[2]))
        if key in ids:
            pairs.add((key,'NOME',m[1]))
    for m in re.finditer(r'(?im)^Raz[aã]o social *[:—-] *([^\n]{2,120})\nCNPJ *[:—-] *([A-Z0-9./-]+)$',text):
        key=('CNPJ',cnpjcheck.normalize(m[2]))
        if key in ids:
            pairs.add((key,'RAZAO SOCIAL',m[1]))
    for m in re.finditer(r'(?m)^(\d{3}\.\d{3}\.\d{3}-\d{2}) +('+NAME+r')(?: +\d+,\d+)? *$',text):
        key = ('CPF',re.sub(r'\D','',m[1]))
        if key in ids:
            pairs.add((key,'NOME',m[2]))
    for m in re.finditer(r'(?im)^(?:propriet[aá]ria[: ]+)?([^\n:]{3,85}?)[ ,.]+(?:CNPJ *(?:N[.º°]?)? *)?(\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})$',text):
        key = ('CNPJ',cnpjcheck.normalize(m[2]))
        if key in ids and re.search(r'\b(LTDA|S/A|S\.A|EIRELI|ME)\b',norm(m[1])):
            pairs.add((key,'RAZÃO SOCIAL',m[1]))
    cpfs = [k for k in ids if k[0]=='CPF']
    if len(cpfs)==1:
        m = re.search(r'(?im)^de\n('+NAME+r'(?:\n'+NAME+r')?)\n\d{3} [^\n]*\ncpf',text)
        if m:
            pairs.add((cpfs[0],'NOME',clean_value(m[1])))
        for k,v in rg(body).items():
            pairs.add((cpfs[0],norm(k),v))
    if len(ids)==1 and next(iter(ids))[0] in ('CPF','CNPJ'):
        key = next(iter(ids))
        for field,value in attrs:
            if field in ('NOME','NASCIMENTO','FILIACAO','IDENTIDADE','RG','ESTADO CIVIL','RAZAO SOCIAL','E-MAIL','TELEFONE'):
                if key[0]=='CNPJ' and field not in ('RAZAO SOCIAL','E-MAIL','TELEFONE'):
                    continue
                if key[0]=='CPF' and field=='RAZAO SOCIAL':
                    continue
                if field=='NOME' and re.search(r'LTDA|S/A|E OUTROS',norm(value)) and key[0]=='CPF':
                    continue
                pairs.add((key,field,value))
    return pairs


def civil(body):
    report = registro_civil.report(body)
    if not report or report.count('- Livro —')!=1:
        return {}
    fields = {}
    for k,v in re.findall(r'(?m)^- ([^\n]+?) — (.+)$',report):
        if k in ('Cartório a conferir','Livro','Folha','Termo','Regime de bens','Data do casamento','Data do registro','Cartório','Lado da folha','Nome de solteiro(a)','Nomes após o casamento','Nomes antes do casamento','Nome adotado','Averbação de CPF') or k.startswith('Filiação de '):
            value=clean_value(v.replace('`',''))
            if k=='Livro':
                value=re.sub(r' · número 0*(\d+)',r'-\1',value)
            if k in ('Folha','Termo') and value.isdigit():
                value=str(int(value))
            fields.setdefault(k,[]).append(value)
    return fields


def property_data(body):
    t=norm(' '.join(body.split()))
    address=re.search(r'\b(RUA|AVENIDA|AV\.) +([A-Z0-9 .-]{1,65}?),? +(?:N[.º°]? *)?(\d{1,6}) *[-,] *APT[O.]? *(\d+\w*)\b',t)
    unit=re.search(r'\bAPARTAMENTO +(?:N[.º°]? *)?(\d+\w*)\b.{0,110}?\b(RUA|AVENIDA|AV\.) ([A-Z0-9 .-]+?), *(?:N[.º°]? *)?(\d+)\b',t)
    fields={}
    if address:
        title=f'{address[1]} {address[2]}, {address[3]} · APTO {address[4]}'
    elif unit:
        title=f'{unit[2]} {unit[3]}, {unit[4]} · APTO {unit[1]}'
    else:
        title=''
    for label,pattern in [
        ('Índice cadastral',r'INDICE CADASTRAL *: *([0-9A-Z]{6} [0-9A-Z]{3} [0-9A-Z]{3} ?[0-9A-Z])\b'),
        ('Fração ideal',r'FRACAO IDEAL *(?:CORRESPONDENTE A|:)? *(\d+,\d+)'),
        ('Matrícula',r'MATRICULA N[º°.]* *(\d[\d.]+) LIVRO'),
        ('Situação',r'SITUACAO DO LANCAMENTO *: *(QUITADO|EM ABERTO|PENDENTE)'),
        ('Data de quitação',r'DATA DE QUITACAO *: *(\d\d/\d\d/\d{4})'),
        ('Alíquota',r'ALIQUOTA *: *(\d{1,2}(?:,\d+)?)%')]:
        m=re.search(pattern,t)
        if m:
            fields[label]=m[1]
    for label,pattern in [('Imposto','VALOR DO IMPOSTO'),('Base de cálculo','VALOR (?:DA )?BASE DE CALCULO'),('Transação','VALOR DA TRANSACAO')]:
        m=re.search(pattern+r' *: *(?:R\$ *)?('+MONEY+')',t)
        if m:
            fields[label]=m[1]
    return title,fields


def refs(items):
    return ', '.join(f'Arquivo {i:02d}'+(f', página {p}' if p else '') for i,p in sorted(items))


def keyval(value):
    return norm(clean_value(value))


def identifier(kind,n):
    if kind=='CPF':
        return f'{n[:3]}.{n[3:6]}.{n[6:9]}-{n[9:]}'
    if kind=='CNPJ':
        return f'{n[:2]}.{n[2:5]}.{n[5:8]}/{n[8:12]}-{n[12:]}'
    return n


def profile_key(kind,n):
    return ('Pessoa' if kind=='CPF' else 'Empresa')+' · '+kind+' '+identifier(kind,n)


LABELS={'NOME':'Nome','RAZAO SOCIAL':'Razão social','FILIACAO':'Filiação',
        'NASCIMENTO':'Nascimento','IDENTIDADE':'Identidade','ESTADO CIVIL':'Estado civil',
        'EXPEDICAO':'Expedição','CASAMENTO':'Casamento','E-MAIL':'E-mail','TELEFONE':'Telefone'}


class Index:
    def __init__(self):
        self.display={}
        self.groups=defaultdict(lambda:defaultdict(lambda:defaultdict(set)))
        self.payments=defaultdict(set)
        self.common=defaultdict(set)
        self.notes=[]
        self.conflicts=[]
        self.profile_sources=defaultdict(set)
        self.organized=set()

    def put(self,group,field,value,ref):
        self.display.setdefault((group,field,keyval(value)),clean_value(value))
        self.groups[group][field][keyval(value)].add(ref)

    def add(self,ref,body,summary,ids,attrs,*,vehicle=False):
        fields=civil(body)
        office_ids=set()
        if all(k in fields for k in ('Livro','Folha','Termo')):
            key='Registro civil · '+' · '.join(k+' '+fields[k][0] for k in ('Livro','Folha','Termo'))
            numbers=set(registro_civil.extract(body))
            offices=fields.get('Cartório',[])
            number=next(iter(numbers)) if len(numbers)==1 else ''
            if number and registro_civil.dv(number[:30])==number[-2:]:
                key+=' · Matrícula '+number
            elif len(offices)==1:
                key+=' · '+offices[0]
            elif offices or numbers or 'Cartório a conferir' in fields:
                key+=' · '+refs({ref})
            else:
                key+=' · Coincidência numérica sem cartório identificado'
            if fields.pop('Cartório a conferir',None):
                self.notes.append('- '+refs({ref})+' — cabeçalho do cartório incompleto. Conferir no original.')
            if len(offices)<=1 and (offices or ' · Matrícula ' in key):
                nums,emails=registro_civil.office_contacts(body)
                office_ids={('CNPJ',n) for n in nums} & ids
                for _,n in sorted(office_ids):
                    self.put(key,'CNPJ da serventia',identifier('CNPJ',n),ref)
                if len(emails)==1:
                    self.put(key,'E-mail da serventia',next(iter(emails)),ref)
                elif emails:
                    self.notes.append('- '+refs({ref})+' — conferir e-mail da serventia ('+' ou '.join(sorted(emails))+').')
            for k,values in fields.items():
                for v in values:
                    self.put(key,k,v,ref)
        remaining=ids-office_ids
        for kind,n in sorted(remaining):
            if kind in ('CPF','CNPJ'):
                group=profile_key(kind,n)
                self.profile_sources[group].add(ref)
                self.groups[group]
        for (kind,n),field,value in sorted(associations(body,summary,ids,attrs)):
            if vehicle and norm(field) in ('NOME','RAZAO SOCIAL'):
                continue
            if (kind,n) not in office_ids:
                self.put(profile_key(kind,n),norm(field),value,ref)
        title,details=property_data(body)
        if title and len(set(re.findall(r'\b(?:APT[O.]?|APARTAMENTO) +(?:N[º°.]* *)?(\d+)',norm(body))))>1:
            self.notes.append('- '+refs({ref})+' — várias unidades na mesma página. Confira a associação dos valores.')
            title=''
        if title:
            for k,v in details.items():
                if k=='Índice cadastral':
                    v=v.replace(' ','')
                if k=='Fração ideal':
                    v=v.rstrip('0').rstrip(',')
                self.put('Imóvel · '+title,k,v,ref)
            if {'Base de cálculo','Alíquota','Imposto'}<=details.keys():
                expected=(amount(details['Base de cálculo'])*amount(details['Alíquota'])/100).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
                ok=expected==amount(details['Imposto'])
                self.put('Imóvel · '+title,'Base × alíquota','confere' if ok else 'diverge',ref)
                if not ok:
                    self.conflicts.append('- '+refs({ref})+' — o imposto diverge da base multiplicada pela alíquota.')
        for value in re.findall(r'R\$\s*('+MONEY+r')\s+VALOR PAGO',norm(body)):
            self.payments[value].add(ref)
        for value in set(re.findall(r'R\$[ \t]*('+MONEY+r')',body)):
            self.common[value].add(ref)

    def finish(self):
        sections={title:[] for title in ('Dados por pessoa','Dados por empresa','Registros civis','Imóveis','Valores recorrentes')}
        for val,rs in self.payments.items():
            matches=[g for g,fields in self.groups.items() if val in fields.get('Imposto',{})]
            if len(matches)==1:
                for ref in rs:
                    self.put(matches[0],'Pagamento possível por valor · confirmar guia','R$ '+val,ref)
            else:
                self.notes.append('- '+refs(rs)+' — pagamento sem associação única por valor.')
        def order(item):
            group,fields=item
            first=min(self.profile_sources.get(group) or {(0,'')})
            return first,group
        titles=defaultdict(set)
        for group in self.profile_sources:
            for label in ('NOME','RAZAO SOCIAL'):
                for name in self.groups[group].get(label,{}):
                    titles[name].add(group)
        for group,fields in sorted(self.groups.items(),key=order):
            sources=set().union(*(r for vals in fields.values() for r in vals.values()))
            sources.update(self.profile_sources.get(group,()))
            self.organized.update(i for i,_ in sources)
            if group in self.profile_sources:
                person=group.startswith('Pessoa')
                rows=sections['Dados por pessoa' if person else 'Dados por empresa']
                label='NOME' if person else 'RAZAO SOCIAL'
                names=fields.get(label,{})
                title=('Nome' if person else 'Razão social')+(' divergente' if names else ' a conferir')
                if len(names)==1:
                    name=next(iter(names))
                    title=self.display[group,label,name]
                    if len(titles[name])>1:
                        title+=' · '+group.split(' · ',1)[1]
                else:
                    title+=' · '+group.split(' · ',1)[1]
                rows.extend(['','### '+title,'','- '+group.split(' · ',1)[1]+' [VALIDADO] ('+refs(sources)+')'])
            else:
                rows=sections['Imóveis' if group.startswith('Imóvel') else 'Registros civis']
                rows.extend(['','### '+group+' · conferir vínculo',''])
            if group.startswith('Imóvel') and 'Matrícula' not in fields:
                self.notes.append('- '+group+' — matrícula não vinculada no lote.')
            if group.startswith('Registro civil'):
                if ' · Matrícula ' not in group:
                    rows.append('- Compare cartório e datas antes de reunir registros com a mesma numeração.')
                if len(fields.get('E-mail da serventia',{}))>1:
                    rows.append('- Contatos distintos nas vias. Confira qual está em uso antes de enviar documentos.')
            for field,values in fields.items():
                lines=[f'- {LABELS.get(field,field)} — {self.display[group,field,val]} ({refs(rs)})' for val,rs in values.items()]
                rows.extend(lines)
                if len(values)>1 and field not in ('Veículos e papéis','E-mail da serventia','Nome de solteiro(a)','Situação','Data de quitação','Pagamento possível por valor · confirmar guia'):
                    self.conflicts.append('- '+group+' · '+field+'\n'+'\n'.join('  '+l for l in lines))
        if any(g.startswith('Pessoa') and 'CASAMENTO' in fs for g,fs in self.groups.items()) and not any(g.startswith('Registro civil · Livro B') for g in self.groups):
            self.notes.append('- Há referência a casamento em RG. Certidão correspondente e regime de bens não confirmados no lote.')
        for val,rs in sorted(self.common.items()):
            if len({i for i,_ in rs})>1:
                sections['Valores recorrentes'].append(f'- Valor repetido · R$ {val} — {refs(rs)}')
        return sections
