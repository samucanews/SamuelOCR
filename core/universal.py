"""Sugestões locais para texto sem classificação especializada."""
from collections import Counter
from datetime import datetime
import re
import unicodedata

from titulos_conteudo import Titles

# Limitar o trabalho mesmo em livros, tabelas e OCR ruidoso.
OPENING = 3200
LIMIT = 50
LINKS = set('de da do e das dos para sobre em com na no a o as os um uma por ao'.split())
STOP = LINKS | set('que se como este esta esse isso mais foi são pela pelo sua seu não nos nas é'.split())
NOISE = re.compile(r'(?i)^(?:página|pagina|sumário|índice|texto|documento|introdução|'
                   r'conteúdo|informações|observações|imagem|arquivo|sem título|'
                   r'transcrição|leitura da imagem|gps|latitude|longitude|metadados)\b')
UNSAFE = re.compile(r'[<>:"/\\|?*\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]|\.\.|https?\b|www\.',re.I)
DEVICE = re.compile(r'(?i)^(?:con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\.|$)')
FIELD = re.compile(r'^([\w ºª.()-]{2,32})\s*[:—]\s*(.{1,90})$')
DATE = re.compile(r'(?:data(?: de (?:emissao|publicacao|inicio|realizacao))?|emissao|publicacao|edicao)')
IDENTITY = ('assunto','tema','projeto','evento','produto','modelo','empresa','cliente','titular',
            'nome','participante','autor','responsavel','contratante','locatario','comprador',
            'favorecido','beneficiario','destinatario','aluno','paciente','organizador')
DETAILS = ('endereco','local','cidade','duracao','tempo de preparo','tempo','referencia',
           'ano','periodo','valor','numero','codigo','protocolo','cpf','cnpj','rg','conta')
LABELS = {'titulo','titulo principal',*IDENTITY,*DETAILS}
TOKEN = re.compile(r"[^\W_]+(?:[-’'][^\W_]+)*")


def key(value):
    return ''.join(c for c in unicodedata.normalize('NFD',value.casefold())
                   if not unicodedata.combining(c))


def clean(value):
    value = ' '.join(value.split()).strip(' .#*_—–-')
    if not value or not value.isprintable() or UNSAFE.search(value) or DEVICE.match(value) or not value[0].isalnum():
        return ''
    return value


def fields(lines):
    found = {}
    for line in lines:
        match = FIELD.fullmatch(line)
        if not match:
            continue
        label = key(match[1].strip())
        value = match[2].strip()
        if DATE.fullmatch(label):
            label = 'data'
            try:
                value = datetime.strptime(value,'%d/%m/%Y' if '/' in value else '%Y-%m-%d').date().isoformat()
            except ValueError:
                value = ''
        elif label not in LABELS:
            continue
        elif label=='cnpj':
            value = value.replace('/','-')
        value = clean(value)
        if label in found and found[label]!=value:
            value = ''
        found[label] = value
    return found


def append(base,items):
    for item in items:
        if item and key(item) not in key(base) and len(base)+3+len(item)<=LIMIT:
            return base+' - '+item
    return base


def phrase(lines):
    """Pares recorrentes em linhas distintas, sem montar frases entre linhas."""
    counts = Counter()
    forms = {}
    for line in lines[:32]:
        if ':' in line or NOISE.match(line) or UNSAFE.search(line):
            continue
        seen = set()
        for clause in re.split('[,.;!?]',line[:160]):
            tokens = TOKEN.findall(clause)
            for a,b in zip(tokens,tokens[1:]):
                pair = (a+' '+b).casefold()
                if (a.isalpha() and b.isalpha() and min(len(a),len(b))>=4
                        and a.casefold() not in STOP and b.casefold() not in STOP and pair not in seen):
                    counts[pair]+=1
                    forms.setdefault(pair,a+' '+b)
                    seen.add(pair)
    if counts:
        best,count = counts.most_common(1)[0]
        if count>=2 and len(forms[best])<=LIMIT:
            return forms[best][:1].upper()+forms[best][1:]
    return ''


def classify(raw):
    opening = raw[:OPENING].split('## Página 2',1)[0]
    lines = [s.strip() for s in opening.splitlines() if s.strip()
             and not s.startswith(('## Página ','### Leitura da imagem','~~~','```','>','|','---'))][:48]
    if not lines:
        return '',''
    data = fields(lines) if ':' in opening or '—' in opening else {}
    folded = opening.casefold()
    # A primeira linha pode ser um título sem formatação ou categoria cadastrada.
    body = ' '.join(lines[1:]).casefold()
    title = data.get('titulo') or data.get('titulo principal') or ''
    best = 20 if title else 0
    for pos,line in enumerate(lines[:6]):
        if len(line)>90 or line.endswith(('.',',',';','!','?')) or FIELD.fullmatch(line):
            continue
        value = clean(line)
        if not value or NOISE.match(value) or len(value)>LIMIT:
            continue
        tokens = value.split()
        if not 1<=len(tokens)<=9 or not tokens[0].isalpha() or len(tokens[0])<3:
            continue
        if tokens[0].casefold() in STOP or tokens[-1].casefold() in LINKS:
            continue
        # Destaque, posição, sintaxe nominal e recorrência são sinais independentes.
        marked = line.startswith(('#','**'))
        repeated = folded.count(value.casefold())>1
        linked = len(tokens)>2 and tokens[1].casefold() in LINKS - {'as','os','a','o'}
        score = (4-pos + 5*marked + 3*value.isupper() + 3*repeated + 2*linked
                 + 2*bool(data) + int(len(tokens)>1) + int(value[0].isupper()))
        if pos==0 and 2<=len(tokens)<=7 and len(body)>=30:
            supported = sum(1 for word in set(value.casefold().split())
                            if len(word)>=4 and word not in STOP and word in body)
            score += min(2,supported*2)
        if len(lines)==1 and ',' in value and not marked:
            continue
        if score>=8 and score>best:
            best,title = score,value
    if not title:
        title = data.get('assunto') or data.get('tema') or phrase(lines)
    if not title or len(title)>LIMIT or NOISE.match(title):
        return '',''
    words = title.split()
    kind = words[0] if len(words)>2 and words[1].casefold() in LINKS else title.split(' - ')[0]
    if DEVICE.match(kind):
        return '',''
    if title.isupper() and len(title)>5:
        title = title.capitalize()
        kind = kind.capitalize()
    identity = [data.get(k) for k in IDENTITY if k not in ('tema','assunto')]
    detail = [data.get(k) for k in ('data','tema','assunto',*DETAILS)]
    descriptive = append(title,identity)
    detailed = append(descriptive,detail+identity)
    if detailed==descriptive and descriptive!=title:
        # Se necessário, abreviar o tipo e preservar o assunto, a identificação e a data.
        if kind!=title and len(words)>2 and words[1].casefold() in LINKS:
            subject = ' '.join(words[2:])
            short = subject[:1].upper()+subject[1:]+descriptive[len(title):]
            compact = append(short,detail)
            if compact!=short:
                return kind,Titles(descriptive,compact)
        detailed = append(title,detail)
        if detailed==title:
            detailed = descriptive
    return kind,Titles(descriptive,detailed)


def enrich(kind,titles,raw):
    """Conservar a leitura especializada e incorporar uma parte identificada."""
    if '### Outra folha' in raw or '## Página 2' in raw or ':' not in raw[:OPENING]:
        return kind,titles
    data = fields(raw[:OPENING].splitlines())
    contract = kind=='Contrato'
    roles = ('contratante','locatario','comprador','cliente') if contract else ('favorecido','beneficiario','destinatario')
    people = {data[k] for k in roles if data.get(k)}
    if len(people)!=1:
        return kind,titles
    person = people.pop()
    base = titles.descriptive
    descriptive = append(base,[person]) if contract else base
    detailed = append(titles.detailed,[person])
    if contract and titles.detailed==base:
        detailed = append(descriptive,[data.get('data'),data.get('valor')])
    return kind,Titles(descriptive,detailed)
