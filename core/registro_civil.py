"""CNJ, art. 473 (Provimento 182/2024). DV conforme manual CRC
https://sistema.registrocivil.org.br/manuais/carga_registros_webservice_v2.7.pdf
"""
import re

BOOKS = {
    '1': ('A', 'Nascimento'), '2': ('B', 'Casamento'),
    '3': ('B Auxiliar', 'Casamento religioso com efeito civil'),
    '4': ('C', 'Óbito'), '5': ('C Auxiliar', 'Natimorto'),
    '6': ('D', 'Registro de proclamas'), '7': ('E', 'Demais atos do registro civil'),
}
CIVIL = re.compile(r'certid[aã]o\s+de\s+(?:nascimento|casamento|[oó]bito)|registro civil das pessoas naturais', re.I)
SEP = r'[\s./–-]{0,5}'
PATTERN = re.compile(r'(?<!\w)([0-9](?:'+SEP+r'[0-9]){29}'+SEP+r'(?:[0-9]'+SEP+r'[0-9]|XX))(?!\w)', re.I)

def dv(base):
    if not re.fullmatch('[0-9]{30}', base):
        raise ValueError('A base precisa de 30 dígitos')
    for _ in range(2):
        total = sum(int(c)*weight for weight,c in enumerate(reversed(base),2))
        remainder = total*10 % 11
        base += '1' if remainder == 10 else str(remainder)
    return base[-2:]

def extract(text):
    for match in PATTERN.finditer(text):
        n = re.sub('[^0-9X]', '', match[1].upper())
        if n[8:10]=='55' and n[14] in BOOKS:
            yield n

def fields(n):
    book, kind = BOOKS[n[14]]
    check = dv(n[:30])
    if n[-2:] == 'XX':
        status = 'XX — sem verificação numérica. Conferir no original.'
    elif check == n[-2:]:
        status = check + ' — compatíveis pelo módulo 11.'
    else:
        status = f'{n[-2:]} — divergentes. Cálculo para a base lida dá {check}. Confira toda a matrícula no original.'
    return [f'- Matrícula — `{n}`', f'- Tipo de registro — {kind}',
            f'- Livro — {book} · número `{n[15:20]}`',
            f'- Folha — `{n[20:23]}`', f'- Termo — `{n[23:30]}`',
            f'- Ano do registro — {n[10:14]}', f'- CNS do cartório — `{n[:6]}`',
            f'- Acervo — `{n[6:8]}`', f'- Serviço — 55 · tipo de livro — {n[14]}',
            f'- Dígitos verificadores — {status}', '']

def report(raw):
    rows = []
    page = '1'
    for part in re.split(r'(?m)^(## Página [0-9]+)[ \t]*$', raw):
        if re.fullmatch(r'## Página [0-9]+',part):
            page = part.split()[-1]
            continue
        segments = re.split(r'<details\b[^>]*>(.*?)</details>',part,flags=re.S|re.I)
        found = {}
        for i, segment in enumerate(segments):
            for n in extract(segment):
                found.setdefault(n,set()).add('alternativa' if i%2 else 'principal')
        main = '\n'.join(segments[::2])
        civil = CIVIL.search(main) or re.search(r'assentos? de (casamento|nascimento|[oó]bito)',main,re.I)
        old = printed(main) if civil and not found else []
        if old:
            rows.append(f'### Página {page} · campos impressos sem validação matemática')
            rows.append('')
            for item in old:
                rows.extend(item+[''])
        if not found and not old and CIVIL.search(part) and re.search(r'matr[ií]cula',part,re.I):
            rows.extend([f'- Página {page} — matrícula civil incompleta ou fora do padrão. Confira livro, folha e termo no original.', ''])
        if len(found)>1:
            rows.extend([f'> Página {page} — mais de uma leitura ou registro. Confira qual corresponde à certidão.', ''])
        for n, sources in found.items():
            rows.extend([f'### Página {page} · leitura '+ ' e '.join(sorted(sources,reverse=True)), '', *fields(n)])
        if len(found)<=1 and len(old)<=1 and (old or found) and re.search(r'(certidão|assentos?) de casamento',main,re.I):
            extra = marriage(main)
            if extra:
                rows.extend(['### Casamento · dados impressos para conferência','',*extra,''])
    if not rows:
        return ''
    return ('## Registro civil\n\n> Confira os campos com a via original. O cálculo não confirma autenticidade. '
            'Se houver divergência, confirme no original antes de usar os dados.\n\n'+'\n'.join(rows)+'\n')

# Certidões em papel e campos complementares. Nunca completar dados entre páginas.
LABEL = r'\s*[:.º°\-–]*\s*(?:n[.º°o]*\s*)?'
BOOK = r'\b(?:livro|liv)\b'+LABEL+r'(?:([ABCDE])\s*[-– ]\s*)?(\d{1,5})\b(?:\s*[-– ]\s*([ABCDE])\b)?'
LEAF = r'\b(?:folhas?|fls?)\b'+LABEL+r'(\d{1,3})\b(?:\s*[-– ]?\s*(verso|frente|v|f)\b)?'
TERM = r'\bt[eê]rmo\b'+LABEL+r'(\d{1,3}(?:\.\d{3}){1,2}|\d{1,7})\b'
MONTHS = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
LONG_DATE = r'(\d{1,2}) de ('+'|'.join(MONTHS)+r') de (\d\.?\d{3})\b'

def printed(text):
    lines = []
    for b in re.finditer(BOOK,text,re.I):
        nearby = text[b.end():b.end()+110]
        leaf = re.search(LEAF,nearby,re.I)
        term = re.search(TERM,nearby,re.I)
        if not leaf or not term or re.search(BOOK,nearby[:max(leaf.start(),term.start())],re.I):
            continue
        letter = (b[1] or b[3] or '').upper()
        side = (leaf[2] or '').lower()
        item = [f'- Livro — {letter or "série a conferir"} · número `{b[2]}`',
                f'- Folha — `{leaf[1]}`', f'- Termo — `{term[1].replace(".", "")}`']
        if side:
            item.append('- Lado da folha — '+('Verso' if side.startswith('v') else 'Frente'))
        if item not in lines:
            lines.append(item)
    return lines

def marriage(text):
    from datetime import date
    lines = []
    flat = ' '.join(text.split())
    def add(label, value):
        entry = f'- {label} — {value}'
        if entry not in lines:
            lines.append(entry)

    def put_date(label,d,m,y):
        try:
            value = date(int(y.replace('.','')),int(m),int(d))
        except ValueError:
            return
        add(label,value.strftime('%d/%m/%Y'))

    for m in re.finditer(r'\b(comunh[ãa]o|separaç[ãa]o)[. ]+(parcial|universal|total|obrigatória|convencional)\b',flat,re.I):
        add('Regime de bens',(m[1]+' '+m[2]).capitalize())
    for m in re.finditer(r'data d[oe] registro do casamento[^\d]{0,165}(\d\d)[ /.-](\d\d)[ /.-](\d{4})\b',flat,re.I):
        put_date('Data do registro',*m.groups())
    for m in re.finditer(r'(celebrado.{0,130}?\bdia|certidão emitida em) '+LONG_DATE,flat,re.I):
        label = 'Emissão' if m[1].lower().startswith('cert') else 'Data do casamento'
        put_date(label,m[2],MONTHS.index(m[3].lower())+1,m[4])
    for m in re.finditer(r'(?:certidão emitida em|dou fé\..{0,85}?) *(\d\d)/(\d\d)/(\d{4})',flat,re.I):
        put_date('Possível emissão (conferir)',*m.groups())
    for m in re.finditer(r'(\d\d/\d\d/\d{4}), nos termos [^.]{0,100}?averbo o CPF',flat,re.I):
        add('Averbação de CPF',m[1])
    for m in re.finditer(r'(?im)^([\wº° ,.-]{1,22}subdistrito de [A-ZÀ-Ü ]{3,55}?)(?:  O conteúdo| *$)',text):
        add('Cartório',' '.join(m[1].split()))

    name = r"[A-Za-zÀ-ÿ'’-]+(?: [A-Za-zÀ-ÿ'’-]+){1,10}"
    for m in re.finditer(r'(?im)^casamento de +('+name+r') *\n(?:[A-Z]{1,3} +)?com +('+name+r') *, *que\s+passou a assinar +('+name+r') *$',text):
        add('Nomes antes do casamento',m[1]+' / '+m[2])
        add('Nome adotado',m[3])
    def parents(person, family):
        if 'NOMES COMPLETOS DE SOLTEIRO' in flat.upper():
            add('Nome de solteiro(a)',person)
        add('Filiação de '+person,family)
    for m in re.finditer(r'(?im)(?:^|\| )('+name+r'), NASCID[OA] AOS [^/]{1,3}/.{1,140}?FILH[OA] DE ([^/|]{3,115})//',flat.replace('DOS CÔNJUGES ', 'DOS CÔNJUGES | ')):
        parents(m[1],m[2])
    clean = [' '.join(x.strip(" /,:\t'").split()) for x in text.splitlines()]
    for i,line in enumerate(clean):
        if re.fullmatch('Filiação *',line,re.I) and i>=2 and i+2<len(clean) and clean[i-1].lower().startswith('nascimento'):
            person = clean[i-2]
            if all(re.fullmatch(name,v) for v in (person,clean[i+1],clean[i+2])):
                parents(person,clean[i+1]+' E '+clean[i+2])
        if 'PASSOU A UTILIZAR' in line.upper():
            names = [n.strip() for n in clean[i+1:i+3] if n for n in n.split('|')]
            if len(names)>=2 and all(re.fullmatch(name,n) for n in names[:2]):
                add('Nomes após o casamento',' / '.join(names[:2]))
    offices = [line.split(' — ',1)[1] for line in lines if line.startswith('- Cartório — ')]
    for office in offices:
        if any(other != office and other.endswith(office) for other in offices):
            lines.remove('- Cartório — '+office)
    return lines
