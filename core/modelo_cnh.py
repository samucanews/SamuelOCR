"""Classificação informativa de layouts por página. Não modifica os validadores."""
from datetime import datetime, date
import re
from quality import norm

UNKNOWN = 'Geração indeterminada'
CURRENT = '2022 em diante · internacional'
TITLE = r'\bCARTEIRA NACIONAL DE HABILITACAO\b'
DATE = r'\b\d{2}/\d{2}/\d{4}\b'


def issued(lines):
    dates = set()
    for i,line in enumerate(lines):
        if not re.search(r'\b(?:DATA (?:DE )?(?:EMISSAO|EXPEDICAO)|4A\s+EMISSAO)\b',line):
            continue
        # Só considerar uma data inequívoca associada ao rótulo de emissão.
        if re.search('VALIDADE|NASCIMENTO|HABILITACAO',line):
            continue
        for row in lines[i:i+2]:
            matches = re.findall(DATE,row)
            if not matches:
                continue
            if len(matches)==1 and not re.search('VALIDADE|NASCIMENTO|HABILITACAO',row):
                try:
                    value = datetime.strptime(matches[0],'%d/%m/%Y').date()
                    if date(1990,1,1)<=value<=date.today():
                        dates.add(value)
                except ValueError:
                    pass
            break
    return dates


def labels(text):
    """Normalização restrita a cabeçalhos com outros campos da carteira."""
    if not re.search('REG(?:IST|1ST)',text,re.I):
        return text
    def fix(m):
        line = norm(m[0])
        if not (re.search(r'VALIDADE.{0,24}HAB',line) or
                re.search(r'4D[ .:-]*CPF.*\b5\b',line)):
            return m[0]
        return re.sub(r'\bREGIST[PR][O0]\b|\bREG1STRO\b','REGISTRO',m[0],flags=re.I)
    return re.sub(r'[^\n]+',fix,text)


def degraded(t):
    # Fotocópia com campos fora de ordem. Não atribuir uma geração por data solta.
    return ('TERRITORIO NACIONAL' in t and 'PLASTIFIC' in t
            and re.search(r'\b(?:PER[MN]ISSAO|VALI[DO]A[DT]E)\b',t)
            and re.search(r'\bFIL[I]?ACAO\b',t)
            and len(re.findall(DATE,t))>=2
            and re.search(r'\b\d{3}\.\d{3}\.\d{3}-\d{2}\b',t)
            and re.search(r'\b[A-Z]{2}\d{9}\b',t))


def classify(text):
    text = labels(text)
    text = norm(text).translate(str.maketrans('АВСЕНКМОРТХ','ABCEHKMOPTX'))
    lines = [' '.join(line.split()) for line in text.splitlines() if line.strip()]
    t = '\n'.join(lines)
    title = bool(re.search(TITLE,t))
    languages = 'DRIVER LICENSE' in t and 'PERMISO DE CONDUCCION' in t
    mrz = bool(re.search(r'(?m)^I<BRA[A-Z0-9<]{20,27}\s*$',t))
    fields = bool(re.search(r'\b4D[ .:-]*CPF\b',t) and re.search(r'\b5[ .:-]*(?:N[°ºO.]? *)?REGISTRO',t))
    table = len(set(re.findall(r'\b(?:A1|B1|C1|D1|C1E|D1E)\b',t)))>=3
    classic = any(re.search(r'\bREGISTRO\b.{0,20}VALIDADE.{0,20}HAB',line) and
                  not re.search(r'\b(?:CPF|4D)\b',line) for line in lines)
    photo_form = 'CPF' in t and 'IDENTIDADE' in t and ('FILI' in t or 'FILLACAO' in t or 'PERMISSAO' in t)
    historic = 'EXAME DE SAUDE' in t and 'CATEGORIA' in t and 'REGISTRO' in t
    modern = (languages and (mrz or title or 'HABIL' in t or 'CPF' in t)) or fields or (mrz and (table or title))
    if not (modern or classic and photo_form or title and
            (historic or photo_form or 'REGISTRO' in t and 'VALIDADE' in t)):
        if degraded(t):
            return UNKNOWN,'Baixa',['Indícios de CNH com campos fora de ordem. Confira no original.']
        return None
    facts = []
    for present,desc in [
        (title,'Título nacional da CNH'),
        (languages,'Título em inglês e espanhol'),
        (mrz,'Linha de leitura mecânica com prefixo I<BRA'),
        (fields,'Campos numerados 4d e 5'),
        (table,'Siglas da tabela internacional de categorias'),
        (classic,'Registro, validade e primeira habilitação na mesma linha'),
        (historic,'Exame de saúde, categoria e registro')]:
        if present:
            facts.append(desc)
    dates = issued(lines)
    issued_on = next(iter(dates)) if len(dates)==1 else None
    if issued_on:
        facts.append('Emissão identificada em '+issued_on.strftime('%d/%m/%Y'))
    if len(dates)>1 or (modern and (classic or historic)) or (modern and issued_on and issued_on<date(2022,6,1)):
        return UNKNOWN,'Baixa',facts+['Indícios conflitantes. Confira se há mais de uma carteira.']
    if modern:
        return CURRENT,'Alta' if sum((languages,mrz,fields,table))>=2 else 'Moderada',facts
    if historic and not photo_form:
        if not issued_on or issued_on.year<=1999:
            return 'Histórico · anos 1990','Moderada',facts
    if issued_on and photo_form:
        if date(1999,1,24)<=issued_on<date(2006,1,1):
            return 'Transição com foto · 1998/1999 a 2006','Moderada',facts
        if classic and date(2006,7,1)<=issued_on<date(2017,1,1):
            return '2006 a 2016','Moderada',facts
        if classic and date(2017,1,1)<=issued_on<date(2022,6,1):
            return '2017 a maio de 2022','Moderada',facts
    if classic and not dates:
        return 'Layout clássico · geração indeterminada','Baixa',facts
    return UNKNOWN,'Baixa',facts+['Indícios insuficientes para datar o modelo.']


def report(raw):
    blocks = re.split(r'(?m)^## Página (\d+)[ \t]*$',raw)
    rows = []
    for page,body in [('1',blocks[0]),*zip(blocks[1::2],blocks[2::2])]:
        parts = re.split(r'<details\b[^>]*>(.*?)</details>',body,flags=re.S|re.I)
        result = classify('\n'.join(parts[::2]))
        alternatives = [r for part in parts[1::2] if (r:=classify(part))]
        if not result and not alternatives:
            continue
        model,confidence,facts = result or alternatives[0]
        if not result:
            confidence='Baixa'
            facts.append('Identificação somente em leitura alternativa')
        if len({r[0] for r in [result,*alternatives] if r and r[1]!='Baixa'})>1:
            model,confidence = UNKNOWN,'Baixa'
            facts=['Leituras de modelos diferentes. Confira a página original.']
        rows.extend([f'### Página {page} · Carteira Nacional de Habilitação','',
                     '- Modelo provável — '+model,'- Confiança na classificação — '+confidence,
                     '- Evidências — '+' · '.join(facts).replace('<','&lt;'),''])
    if not rows:
        return ''
    return '## Identificação do modelo da CNH\n\n'+'\n'.join(rows)+'\n> A classificação do modelo não valida o número de registro.\n\n'
