"""Apresentação de áreas e nomes de matrículas. Usa só a leitura principal."""
import re
import unicodedata

import cnm

READING = '## Leitura da matrícula com áreas em m²'
LIMIT = 120
UNIT = re.compile(r"(?<![\w.,])(\d+(?:\.\d{3})*(?:,[ \t]*\d+)?)[ \t]*"
                  r"m[ \t]*(²|2|\^2|z|[?'’ª%*])(?!\w)",re.I)
AREA = re.compile(r'\b[áa]rea(?:\s+[a-záàâãéêíóôõúç]+){0,9}\s*[:=-]?\s*$',re.I)
LINEAR = re.compile(r'\b(?:frente|fundos?|lateral|testada|comprimento|largura|altura|'
                    r'per[ií]metro|dist[aâ]ncia|confronta\w*|divisa|extens[aã]o)\b',re.I)
PROPERTY = re.compile(r'(?im)^[ \t]*(?:descri[çc][ãa]o do )?im[óo ]vel[ \t]*[:–-][ \t]*')
END = re.compile(r'\b(?:propriet\.?[aá]ri[oa]s?|titulares?|adquirentes?|transmitentes?|'
                 r'registro anterior|origem|domiciliad[oa]|residente|sede|CPF|CNPJ|'
                 r'qualifica[çc][ãa]o|confronta\w*|averba[çc][ãa]o)\b|'
                 r'(?m:^[ \t]*(?:Av|R)[. -]+\d+|^## )',re.I)
OFFICE = re.compile(r'\b(\d{1,3})\s*[º°]\s*(?:of[ií]cio de )?registro de im[óo]veis\b',re.I)


def is_sheet(text):
    return bool(re.search(r'\bmatr[ií]cula\b',text,re.I) and (
        re.search(r'\bregistro de im[óo]veis\b',text,re.I) or
        HEADER.search(text) and (PROPERTY.search(text) or
        re.search(r'\bLivro\s*(?:n[.º°o]*\s*)?2\b|^(?:Av|R)[. -]+\d+[- ]',text,re.M|re.I))))


# Lista fechada. Não juntar nomes, números, palavras entre páginas ou hifens lexicais.
BROKEN = re.compile(r'\b([^\W\d_]{1,18})[-~][ \t]*\r?\n[ \t]*'
                    r'(t[ \t]+i[ \t]+va|[^\W\d_]{1,18})\b',re.I)
WORDS = frozenset("""municipio município matricula matrícula imóvel imovel bairro livro
privativa privativo terreno unidade residencial limites confrontações respectiva
constante coberta construída construídas edificado registro anterior originária
construção garagem apartamento averbação adquirente domiciliado residente""".split())


def join_word(m):
    word=m[1]+re.sub(r'[ \t]','',m[2])
    return word if word.lower() in WORDS else m[0]


ACCENTS = re.compile(
    r'(?:\b|^(?=[ \t]))(?:'
    r'\b(?:neste|deste)\s+(?P<city>municipio)\b'
    r'|\b(?:presente|desta|nesta)\s+(?P<sheet>matricula)\b'
    r'|\bda\s+(?P<reference>matricula)(?=\s+(?:origin[áa]ria\b|n[º°.o]\s*\d))'
    r'|^[ \t]*(?P<header>matricula)(?=\s+(?:\w{6,10}\s+geral\s+livro\b|registro geral|n[º°.]|\d))'
    r'|^[ \t]*(?P<property>im[ o]vel)(?=[ \t]*:)'
    r'|\b(?P<floor>nivel)(?=\s+\d+\s*[-–]\s*(?:residencial|garagem|pilotis|caixa d[’\x27 ]?[áa]gua)\b)'
    r'|(?<=, )(?P<truncated>unicípio)(?=\.[ \t]+Dou\b)'
    r'|(?P<area>\barea)(?=\s+(?:privativa|real|total|constru[ií]da)\b))',re.I|re.M)
SPELLING = dict(city='município',sheet='matrícula',reference='matrícula',
                header='matrícula',property='imóvel',floor='nível',area='área',truncated='município')


def accent(m):
    term=m[m.lastgroup]
    word=SPELLING[m.lastgroup]
    if term.isupper():
        fixed=word.upper()
    elif len(term)==len(word):
        fixed=''.join(b.upper() if a.isupper() else b for a,b in zip(term,word))
    else:
        fixed=word.capitalize() if term.istitle() else word
    return m[0][:-len(term)]+fixed


def accents(text):
    """Correções fechadas de expressões registrais, só na apresentação."""
    return ACCENTS.sub(accent,text)


# Não interpretar O como zero nem escolher o separador decimal ausente.
UNCLEAR = re.compile(r"\b\d{1,6}(?:[ \t]*,[ \t]*[0-9O]{0,4}O[0-9O]{0,4}[ \t]*m[ª²2]"
                     r"|[ \t]+\d{2,4}[ \t]*rn2)(?!\w)",re.I)


def reading(main):
    """Normalizar a apresentação sem reconstruir valores ou alterar a auditoria."""
    if not is_sheet(main):
        return ''
    joined=BROKEN.sub(join_word,main) if '-' in main or '~' in main else main
    uncertain=[]
    def replace(m):
        value=m[1].replace(' ','').replace('\t','')
        if m[2] not in ('²','2','^2') or re.search(r'm\s+2',m[0],re.I):
            context=AREA.search(joined[max(0,m.start()-110):m.start()])
            if not context or LINEAR.search(context[0]):
                return m[0]
            uncertain.append(value)
        return value+' m²'
    clean=accents(UNIT.sub(replace,joined))
    unclear=list(dict.fromkeys(UNCLEAR.findall(joined)))
    if clean==main and not unclear:
        return ''
    note='> As leituras originais estão na transcrição bruta do Markdown individual.'
    if uncertain:
        note+='\n> Unidade provável pelo contexto de área. Confira no original — '+' · '.join(dict.fromkeys(uncertain))+'.'
    if unclear:
        note+='\n> Medida com dígitos ou separador incertos. Leitura mantida para conferência — '+' · '.join(unclear)+'.'
    clean=re.sub(r'(?m)^## Página (\d+) *$',r'#### Página \1',clean.strip())
    return READING+'\n\n'+note+'\n\n'+clean+'\n\n'


# Para nomenclatura apenas. O reconhecimento de CNM tem critérios próprios.
REG_NUMBER=r'(?:\d(?:[ \t]*\d){0,2}(?:[ \t]*\.(?:[ \t]*\d){3}){1,2}|\d(?:[ \t]*\d){0,6})'
HEADER=re.compile(
    r'^[ \t]*matr[ií]cula[ \t:–-]*(?:(?:n[uú]mero|n[º°o.]*|#)[ \t]*)?'
    r'('+REG_NUMBER+r')(?=[ \t]*(?:[,;|–-]?[ \t]*(?:ficha|livro|data|folha)\b|$))'
    r'(?:[ \t,;|–-]*livro[ \t]*(?:n[º°o.]?[ \t]*)?0?([23])\b)?',re.I|re.M)


def compact(value):
    return re.sub(r'[ \t]+','',value)


BOX=re.compile(
    r'^[ \t]*matr[ií]cula[ \t]*(?:registro geral[ \t]+livro[ \t]+2\b[^\n]{0,25})?\r?\n'
    r'[ \t]*(\d(?:[ \t]*\d){0,2}[ \t]*\.(?:[ \t]*\d){3}|\d{1,7})(?=[ \t}]|$)',re.I|re.M)
ACT=re.compile(r'^[ \t]*(?:av|r)[. -]+\d+(?:[ \t]*-[ \t]*|[ \t]+)(\d{1,3}(?:[ \t]*\.[ \t]*\d{3}){1,2}|\d{1,7})(?!\d|[ \t]*\.[ \t]*\d|[ \t]+\d)',re.I|re.M)


def number(text):
    # O registro anterior pode começar em outra linha, antes dos atos.
    headers=[]
    books=set()
    for m in HEADER.finditer(text):
        if re.search(r'(?:registro anterior|origem)\s*[:–-]?\s*$',text[max(0,m.start()-60):m.start()],re.I):
            continue
        headers.append(compact(m[1]))
        if m[2]:
            books.add(m[2])
    acts={int(compact(x).replace('.','')) for x in ACT.findall(text)}
    for m in BOX.finditer(text):
        if not headers and (m.start()>1600 or ACT.search(text,0,m.start()) or
                            re.search(r'(?i)\b(?:registro anterior|origem)\b',text[:m.start()])):
            return ''
        if not PROPERTY.search(text,m.end(),m.end()+130):
            continue
        value=re.sub(r'\s','',m[1])
        if int(value.replace('.','')) not in acts:
            return ''
        headers.append(value)
    if not headers or books-{'2'}:
        return ''
    ids={int(h.replace('.','')) for h in headers}
    for code in cnm.CODE.finditer(text):
        digits=re.sub(r'\D','',code[0])
        if len(digits)==16:
            ids.add(int(digits[7:14]))
    ids.update(acts)
    return headers[0] if len(ids)==1 and 0 not in ids else ''


def office(text):
    values=set(OFFICE.findall(text))
    return next(iter(values))+'º RI' if len(values)==1 else ''


MARK = r'(?:n[.º°o]*\s*|n[uú]mero\s*)?'
STREET = r"(?:Rua|R\.|Avenida|Av\.|Travessa|Alameda|Pra[çc]a|Estrada|Rodovia)\s+[\w'’ -]{1,65}?"
DOOR = r'\d{1,3}(?:\.\d{3}){1,2}|\d{1,6}[A-Z]?'
AFTER = re.compile(rf'\b({STREET})(?:,\s*{MARK}|\s+n[.º°o]+\s*)({DOOR})(?=[,; .]|$)',re.I)
BEFORE = re.compile(rf'\bn[.º°o]+\s*({DOOR})\s*,?\s*(?:da|na|de)\s+({STREET})(?=[,;.]|$)',re.I)
UNIT_NAME = re.compile(rf'\b(apartamento|apto\.?|cobertura|sala|loja|bloco|unidade|casa)\s+{MARK}(\d{{1,5}}[a-z]?|[a-z])(?=[,; .]|$)',re.I)
PLACE = r"[A-Za-zÀ-ÖØ-öø-ÿ'’ -]{2,45}?"


BLOCK=re.compile(
    rf'(?im)^im[óo]vel:\s*lote (?:de terreno )?(?:de )?{MARK}(\d+)\b[^\n]{{0,60}}?'
    rf'quadra\s+{MARK}(\d{{1,4}})-([a-z])\s*\([^)]{{1,28}}["“]([a-z])["”]\)')


def corroborate(main,original):
    """Só para títulos. Exigir mesmo lote, número e letra por extenso na alternativa."""
    if re.search(r'(?im)^matr[ií]cula[ \t]+im[óo]vel|^im[óo]vel\s+constitu[ií]do pelo lote',main[:1600]):
        main=old_description(main,original)
    if not BOX.search(main) or not BLOCK.search(main):
        return main
    evidence=set()
    for alt in re.findall(r'<details\b[^>]*>(.*?)</details>',original,re.S|re.I):
        for lot,num,letter,written in BLOCK.findall(alt.upper()):
            if letter==written:
                evidence.add((lot,num,letter))
    def resolve(m):
        lot,num,letter,written=m[1],m[2],m[3].upper(),m[4].upper()
        if letter==written:
            return m[0]
        if (lot,num,written) not in evidence:
            return m[0][:m.start(2)-m.start()]+'?'
        return m[0][:m.start(3)-m.start()]+written+m[0][m.end(3)-m.start():]
    return BLOCK.sub(resolve,main)


def locality(text,body):
    # "Deste município" exige também local dos atos e UF no documento.
    if not re.search(r'\b[dn]este munic[ií]pio\b',body,re.I):
        return ''
    places=set(re.findall(r'(?im)^(?:av|r)[. -]+\d+[ -]+[\d.]+[^\n:]{0,45}:\s*('+PLACE+r'),\s*\d',text))
    if len(places)!=1:
        return ''
    city=places.pop()
    states=set(re.findall(r'\b'+re.escape(city)+r'\s*[-/]\s*([A-Z]{2})\b',text,re.I))
    if re.search(r'\b'+re.escape(city)+r'\s*-\s*Minas Gerais\b',text,re.I):
        states.add('MG')
    return city+' '+states.pop().upper() if len(states)==1 else ''


CAPITALS={
    'AC':'Rio Branco','AL':'Maceió','AP':'Macapá','AM':'Manaus','BA':'Salvador',
    'CE':'Fortaleza','DF':'Brasília','ES':'Vitória','GO':'Goiânia','MA':'São Luís',
    'MT':'Cuiabá','MS':'Campo Grande','MG':'Belo Horizonte','PA':'Belém',
    'PB':'João Pessoa','PR':'Curitiba','PE':'Recife','PI':'Teresina',
    'RJ':'Rio de Janeiro','RN':'Natal','RS':'Porto Alegre','RO':'Porto Velho',
    'RR':'Boa Vista','SC':'Florianópolis','SP':'São Paulo','SE':'Aracaju','TO':'Palmas',
}


def capital_from_header(header):
    """Só quando a descrição situa o imóvel na capital e a ficha confirma cidade e UF."""
    from cpfcheck import NAMES
    pairs=re.findall(rf'(?im)^({PLACE})[ \t]*[-/][ \t]*({PLACE})[ \t]*$',header)
    found={city+' '+uf for a,b in pairs for uf,city in CAPITALS.items()
           if a.strip().casefold()==city.casefold()
           and b.strip().casefold() in (uf.lower(),NAMES[uf].casefold())}
    return found.pop() if len(found)==1 else ''


def address(text):
    """Limitar a coleta às descrições iniciais, antes das partes e dos atos."""
    starts=[m for m in PROPERTY.finditer(text)
            if not re.search(r'(?i)índice cadastral do\s*$',text[max(0,m.start()-48):m.start()])]
    if not starts:
        return []
    first=text[:starts[0].end()]
    boxed=bool(BOX.search(first))
    if not (boxed or HEADER.search(first)) or re.search(r'(?im)^[ \t]*(?:Av|R)[. -]+\d+|\bregistro anterior\b',first):
        return []
    if len(starts)>1 and (len(starts)>4 or not (boxed or len(HEADER.findall(text))>=len(starts))):
        return []
    bodies=[]
    for j,m in enumerate(starts):
        end=starts[j+1].start() if j+1<len(starts) else len(text)
        section=text[m.end():min(end,m.end()+1600)]
        # A fração de terreno pode preceder a unidade autônoma.
        section=re.sub(r'(?i)confronta[çc][õo]es da planta respectiva,\s+que corresponder[áa]\s+ao\s+(?=apto\.)',
                       'unidade correspondente ',section)
        part=END.split(section,maxsplit=1)[0]
        bodies.append(' '.join(re.sub(r'(?i)bair-\s*\n\s*ro\b','bairro',part).split()))
    if len(bodies)>1 and len({x.split(' ',1)[0].lower() for x in bodies})!=1:
        return []
    body=' '.join(bodies)
    body=re.sub(r'(?i)\bapt[?º°]\s+(?=\d)', 'Apto ',body)
    body=re.sub(r'(?i)\bapto\.? de cobertura (?=\d)', 'Cobertura ',body)
    pairs=set(AFTER.findall(body))
    pairs.update((street,num) for num,street in BEFORE.findall(body))
    if len(pairs)>1 or re.search(r'(?i)\bn[º°]s\s+\d',body):
        return []
    if not pairs:
        lots=set(re.findall(rf'(?i)^lote (?:de terreno )?(?:de )?{MARK}(\d{{1,5}})\b','\n'.join(bodies),re.M))
        if len(lots)!=1 or not all(re.match(r'(?i)lote\b',x) for x in bodies):
            return []
        parts=['Lote '+lots.pop()]
        blocks=set(re.findall(rf'(?i)\bquadra\s+{MARK}(\d{{1,4}}(?:-?[a-z])?)\b',body))
        if len(blocks)!=1:
            return []
        parts.append('Quadra '+blocks.pop().upper())
    else:
        street,num=pairs.pop()
        if re.search(r'\d{6}|_|(?:\b(?:CEP|RG|CPF|CNPJ|residente|domic[ií]lio|sede)\b)',street,re.I):
            return []
        street=re.sub(r'^R\. ', 'Rua ',street,flags=re.I)
        street=re.sub(r'^Av\. ', 'Avenida ',street,flags=re.I)
        parts=[f'{street[0].upper()+street[1:]}, {num}']
    units={}
    for kind,value in UNIT_NAME.findall(body):
        key='Apto' if kind.lower().startswith('ap') else kind.capitalize()
        units.setdefault(key,set()).add(value)
    if any(len(v)>1 for v in units.values()):
        return []
    for key in ('Apto','Cobertura','Sala','Loja','Bloco','Unidade','Casa'):
        if key in units:
            parts.append(key+' '+next(iter(units[key])))
    if 'Cobertura' in units:
        buildings=set(re.findall(rf'(?i)\bdo edif[ií]cio ({PLACE}) (?=\(em constru[çc][ãa]o\))',body))
        if len(buildings)==1:
            parts.append(buildings.pop())
    districts=set(re.findall(rf'\bbairro\s*[:\-]?\s+({PLACE})(?=[,;.]|$)',body,re.I))
    if districts and len({d.casefold() for d in districts})==1:
        districts={min(districts,key=lambda d:(d.isupper(),d))}
    if len(districts)>1 and len({unicodedata.normalize('NFD',d).encode('ascii','ignore') for d in districts})==1:
        districts={d for d in districts if 'ü' not in d.lower()}
    if len(districts)==1:
        parts.append(districts.pop())
    cities=set(re.findall(rf'\bmunic[ií]pio(?: de|:)?\s+({PLACE})\s*[/\-]\s*([A-Z]{{2}})\b',body,re.I))
    if len(cities)==1:
        city,state=cities.pop()
        parts.append(city.strip()+' '+state.upper())
    elif not cities and re.search(r'(?i)\bn/capital\b',body):
        city=capital_from_header(first)
        if city:
            parts.append(city)
    elif not cities and boxed:
        city=locality(text,body)
        if city:
            parts.append(city)
    return parts


# Uma remissão só serve quando identifica expressamente o mesmo imóvel.
REFERENCE=re.compile(
    r'\bmatr[ií]cula\s+('+REG_NUMBER+r'),\s+referente ao im[óo]vel situado na\s+'
    rf'({STREET}),\s*{MARK}({DOOR})\s*[/,]\s*ap(?:artamento|to\.?)\s*{MARK}(\d{{1,5}}[a-z]?)\b',re.I)


def confirmed_address(text,value):
    parts=address(text)
    if 'referente ao im' not in text.lower():
        return parts
    # Releitura local apenas se já houver porta e unidade independentes.
    if len(parts)==2 and parts[1].startswith('Apto '):
        text=re.sub(r'(?i)(referente ao im[óo])[^\s\d]{1,3}(?= situado na )',r'\1vel',text)
        text=re.sub(r'(?i)(\d) [Il|] (?=apto\.?)',r'\1 / ',text)
    refs=set()
    for m in REFERENCE.finditer(text):
        if compact(m[1]).replace('.','')!=value.replace('.',''):
            continue
        city=re.search(r'\b(?:cidade|munic[ií]pio) de ('+PLACE+r')\s*[/\-]\s*([A-Z]{2})\b',
                       text[m.end():m.end()+100],re.I)
        refs.add((m[2],m[3],m[4],city[1]+' '+city[2].upper() if city else ''))
    if len(refs)!=1:
        return [] if refs else parts
    street,door,unit,city=refs.pop()
    pair=[street+', '+door,'Apto '+unit]
    if parts:
        if parts[:2]!=pair:
            return []
        return parts+[city] if len(parts)==2 and city else parts
    # Colunas misturadas: confirmar logradouro, porta e unidade na descrição
    # inicial. Não pesquisar endereços de partes nem de correspondência.
    starts=list(PROPERTY.finditer(text))
    if len(starts)!=1 or starts[0].start()>1600 or unit==door:
        return []
    start=starts[0].end()
    body=END.split(text[start:start+500],maxsplit=1)[0]
    last=street.split()[-1]
    if (len(last)<5 or not re.search(r'\b'+re.escape(last)+r'\b',body,re.I)
            or not re.match(r'apartamento\s+'+re.escape(door)+r',\s+com [áa]rea',body,re.I)
            or not re.search(r'\bprivativa\s+'+re.escape(unit)+r',',body,re.I)
            or AFTER.search(' '.join(body.split()))):
        return []
    return pair+([city] if city else [])



# Os ajustes abaixo são exclusivos da sugestão de nome.
COLUMN = re.compile(
    r'(?im)^matr[ií]cula[ \t]+(?:livro[ \t]+n[°ºo.]*[ \t]*0?2[ \t]+)?registro anterior[^\n]*\n'
    r'(?:livro[^\n]*\b2\b|registro geral[^\n]*|(?:r|av)[. -]+\d+-[\d.]+,[ \t]*L[º°o.]+)\s*\n'
    r'(\d{1,3}(?:\.\d{3}){1,2}|\d{1,7})[ \t]+registro (?:geral|de im[óo]veis)\b')
PROTOCOL = re.compile(
    rf'(?im)^matr[ií]cula[ \t:]+({REG_NUMBER})[ \t]+p(?:rot(?:ocolo)?)?\.[ \t]*[\d.]+[ \t]+data\b')
DEED_SHEET = re.compile(
    r'(?im)^## Página \d+\s+(?=[^#]{0,400}^matr[ií]cula[ \t]+livro [^\n]*\b2\b)')


def printed(value):
    digits=compact(value).replace('.','')
    if len(digits)>9:
        return ''
    return re.sub(r'(?<=\d)(?=(?:\d{3})+$)', '.', digits)


BROKEN_ACT=re.compile(
    r'(?im)^([ \t]*(?:av|r)[. -]+\d+[ -]+)(\d{1,3})[.,]{2}(\d{3})(?!\d|[.,]\d)(?=\.?[ \t]|\.?$)')


def title_fields(text):
    """Unificar cabeçalhos em colunas somente se os atos confirmarem o número."""
    columns={printed(m[1]) for pattern in (COLUMN,PROTOCOL) for m in pattern.finditer(text)}
    # Remover o ato anterior somente dentro do cabeçalho de duas colunas.
    outside=COLUMN.sub('',text) if columns else text
    if BROKEN_ACT.search(outside):
        clean=BROKEN_ACT.sub('',outside)
        ids=columns | {printed(m[1]) for m in HEADER.finditer(clean)}
        acts={printed(x) for x in ACT.findall(clean)}
        fixed={printed(m[2]+m[3]) for m in BROKEN_ACT.finditer(text)}
        if len(ids)!=1 or ids!=acts or ids!=fixed:
            return ''
        text=BROKEN_ACT.sub(r'\1\2.\3',text)
        outside=clean
    if not columns:
        return text
    acts={printed(x) for x in ACT.findall(outside)}
    if len(columns)!=1 or acts!=columns:
        return ''
    def replace(m):
        return 'Matrícula '+printed(m[1])+(' Livro 2' if m.re==COLUMN else ' DATA')
    text=PROTOCOL.sub(replace,text)
    text=COLUMN.sub(replace,text)
    return re.sub(r'(?im)^im[óo]vel\s+(?=constitu[ií]do\b)', 'Imóvel: ',text)


def attached_sheet(text):
    """None para mera citação, texto vazio para ficha anexa sem número seguro."""
    start=DEED_SHEET.search(text)
    if not start or not COLUMN.search(text,start.start(),start.end()+600):
        return None
    sheet=title_fields(text[start.start():])
    value=number(sheet)
    cited=re.findall(r'(?i)\bmatriculad[oa] sob (?:o )?n[°ºo.]*\s*([\d.]+)',text[:start.start()])
    if value and {printed(x) for x in cited}=={printed(value)}:
        return sheet
    return ''


def plain(value):
    return unicodedata.normalize('NFD',value.casefold()).encode('ascii','ignore').decode().strip()


# Fichas antigas. Restringir a leitura às células e ao início de Características.
HOUSE_GRID=re.compile(
    rf'(?im)^({PLACE})[ \t]+-[ \t]+[\d.]+[^\n]*\nBAIRRO[^\n]*\n'
    r'(\d+)\s+(\d+)[^\n]*\n([\d.]+)[ \t]+LOTE\s+QUADRA[^\n]*\n'
    rf'({PLACE})[ \t]+-[ \t]+casa[ \t]+-[ \t]+n[.º°]*[ \t]+(\d{{1,6}})\b')
HOUSE_LINE=re.compile(
    rf'(?im)^caracter[ií]sticas[^\n]*\n(?:[^\n]{{1,10}}\n)?Casa residenc\w+,\s+[aà] rua ({PLACE}),\s*(\d{{1,6}})\b')
LOT_LINE=re.compile(
    rf'(?i)\bim[óo]vel\s+constitu[ií]do pelo lote (\d+), do quarteir[ãa]o (\d+), do\s+'
    rf'bairro ({PLACE}),? nesta capita[li]\b')


def old_description(main,original):
    """Reconciliar só a cópia para títulos. A alternativa precisa confirmar a mesma ficha."""
    page=main.split('## Página 2',1)[0][:3200]
    source=original.split('## Página 2',1)[0]
    alts=re.findall(r'<details><summary>[^<]*(?:Tesseract|Vision)[^<]*</summary>(.*?)</details>',source,re.S|re.I)
    lot=LOT_LINE.search(page)
    if lot and COLUMN.search(page):
        districts={a[3] for alt in alts for a in LOT_LINE.finditer(alt)
                   if a.groups()[:2]==lot.groups()[:2]}
        if len(districts)==1:
            district=districts.pop()
            other=rf'(?i)quarteir[ãa]o {lot[2]} do bairro {re.escape(district)}, originou-se'
            if re.search(other,page):
                return main[:lot.start(3)]+district+main[lot.end(3):]
        return main
    grid=HOUSE_GRID.search(page)
    if not grid or not re.search(r'(?im)^matr[ií]cula\s+im[óo]vel\s+registro anterior',page):
        return main
    street,door=grid[5],grid[6]
    if not ACT.search(main):
        return main
    streets={name for body in [page,*alts] for name,num in HOUSE_LINE.findall(body)
             if num==door and plain(name)==plain(street)}
    if len(streets)!=1:
        return main
    first=HOUSE_LINE.search(page)
    if not first or first[2]!=door:
        return main
    return main[:first.start(1)]+streets.pop()+main[first.end(1):]


def table_house(text,value):
    page=text[:3200].split('## Página 2')[0]
    grid=HOUSE_GRID.search(page)
    if not grid or printed(grid[4])!=printed(value) or not ACT.search(text):
        return []
    lines=HOUSE_LINE.findall(page)
    if len(lines)!=1:
        return []
    street,door=lines[0]
    if door!=grid[6] or plain(street)!=plain(grid[5]):
        return []
    return [f'Rua {street}, {door}',grid[1].strip()]


def prose_lot(text):
    match=re.search(r'(?i)im[óo]vel: constitu[ií]do pelo lote (\d+), do quarteir[ãa]o (\d+), do\s+'
                    rf'bairro ({PLACE}),? nesta capita[li]\b',text[:1500])
    if not match or not HEADER.search(text,0,match.start()):
        return []
    lot,block,district=match.groups()
    parts=['Lote '+lot,'Quadra '+block]
    if re.search(rf'(?i)quarteir[ãa]o {block} do bairro {re.escape(district)}, originou-se',text):
        parts.append(district)
    city=capital_from_header(re.sub(r'(?im)^DATA[ \t]+','',text[:match.start()]))
    if city:
        parts.append(city)
    return parts


def table_lot(text,value):
    """Só aceitar a quadra associada ao bairro do quadro e ao lote atual."""
    page=re.split(r'(?m)^## Página [2-9]\d*\b',text[:3500],maxsplit=1)[0]
    if not re.search(r'(?im)^im[óo]vel[^\n]*registro anterior',page):
        return []
    rows=re.findall(r'(?im)^(?:([\d.]+)\s+)?lote[ \t]+(\d+)\s+quadra\b[ \t]*(\d*)',page)
    if not rows or {printed(x) for x,_,_ in rows if x}!={printed(value)} or not ACT.search(text):
        return []
    lots={x for _,x,_ in rows}
    if len(lots)!=1:
        return []
    lot=lots.pop()
    blocks={b for _,_,b in rows if b}
    matches=set()
    for section in re.split(r'(?im)^caracter[ií]sticas\s*$',page)[1:]:
        body=' '.join(section[:310].split())
        if not re.match(rf'(?i)lote {MARK}{lot}\b',body):
            continue
        for block,district in re.findall(rf'(?i)\b(?:quadra|quarteir[ãa]o) (\d+) (?:do|ão) bairro ({PLACE}),',body):
            if re.search(r'(?im)^bairro[ \t]+'+re.escape(district)+r'\b',page):
                matches.add((block,district))
    if len(matches)!=1:
        return []
    block,district=matches.pop()
    if blocks and blocks!={block}:
        return []
    if not blocks and not re.search(rf'(?i)(?:certificou|cer-\s*tificou|consta) que o lote\s+{lot}\s+do\s+quarteir[ãa]o\s+{block}\b',text):
        return []
    return ['Lote '+lot,'Quadra '+block,district]


def title(text,level,kind='Matrícula'):
    text=unicodedata.normalize('NFC',text)
    value=number(text)
    if not value or level=='discreto':
        return kind
    result=kind+' '+value
    if level=='detalhado':
        for part in confirmed_address(text,value) or table_lot(text,value) or table_house(text,value) or prose_lot(text):
            if len(result)+3+len(part)>LIMIT:
                break
            result+=' - '+part
    return result
