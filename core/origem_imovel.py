"""Referências de origem em escrituras e fichas. Somente evidência documental local."""
from dataclasses import dataclass
import re

import cnm
from registro_civil import calendar_dates
from quality import norm

NUM = cnm.NUMBER
MARK = r'(?:N[.º°O"]* *)?'
BOOK = r'\d{1,4}(?: *[-–] *[A-Z]{1,4})?'
LEAF = r'\d{1,6}(?:[/-]\d{1,6})?(?: *[FV]\b| *VERSO\b)?'
PREV = r'REGISTRO\s+ANTER[IL]OR'
# Campos próximos e rotulados. Um número de livro isolado não classifica o ato.
REFERENCE = re.compile(
    rf'\b(TRANSCRICAO|REGISTRAD[OA]|TRANSCRIT[OA]|REGISTRO|INSCRICAO|MATRICULA)'
    rf' *:?\s*(?:SOB (?:O )?)?{MARK}({NUM})[, .-]+(?:NO |DO |DE )?LIVRO *{MARK}({BOOK})\b'
    rf'(?:[, .-]+(?:AS? )?(?:FOLHAS?|FLS?\.?) *({LEAF}))?'
    r'[, .-]+(?:D[OA] )?(?:CARTORIO DO )?(\d{1,3}) *[º°] *(?:OFICIO DE )?(?:REGISTRO DE IMOVEIS|RI)\b')
PRIOR = re.compile(
    rf'\b{PREV} *[:–-]? *(?:(?:TRANSCRICAO|REGISTRO|MATRICULA) *)?{MARK}({NUM})'
    rf'[, .|–-]+(?:DO )?LIVRO *{MARK}({BOOK})\b'
    rf'(?:[, .|–-]+(?:FOLHAS?|FLS?\.?) *({LEAF}))?'
    r'(?:[, .|–-]+(?:DO )?(\d{1,3}) *[º°] *(?:OFICIO(?: DE REGISTRO DE IMOVEIS)?|OF\.?|RI|REGISTRO DE IMOVEIS))?')
NOTES = re.compile(rf'\bLIVRO *[:.]? *{MARK}({BOOK})\b.{{0,90}}?\b(?:FOLHAS?|FLS?\.) *:? *({LEAF})\b')
STREET = r'(?:RUA|AVENIDA|TRAVESSA|ALAMEDA|PRACA|ESTRADA) [A-Z0-9 \'’-]{1,50}?'
DOOR = r'\d{1,3}(?:[.,]\d{3})+|\d{1,6}[A-Z]?'
BEFORE = re.compile(rf'\bN[º°".O]+ *({DOOR}) *,? *(?:DA|NA|A|DE) +({STREET})(?=,|\.|$)')
AFTER = re.compile(rf'\b({STREET}) *(?:, *{MARK}| +N[º°O.]+ *)({DOOR})\b')
PLOT = re.compile(rf'\bLOTE +{MARK}(\d{{1,5}}(?:-?[A-Z])?)\b.{{0,40}}?\b(?:QUADRA|QUARTEIRAO) +{MARK}(\d{{1,5}}(?:-?[A-Z])?)\b')


def compact(text):
    return ' '.join(norm(text).split())


def integer(text):
    return int(text.replace('.', '').replace(',', ''))


def one(values):
    distinct = set(values)
    return next(iter(distinct)) if len(distinct) == 1 else None


def readings(raw):
    parts = re.split(r'<details\b[^>]*>(.*?)</details>', raw, flags=re.S | re.I)
    yield 'principal', '\n'.join(parts[::2])
    for part in parts[1::2]:
        title, _, text = part.partition('</summary>')
        engine = re.search(r'Apple Vision|Tesseract|RapidOCR', title[:140])
        yield 'alternativa' + (' de ' + engine[0] if engine else ''), text or part


def positional(reading):
    """Separa as colunas pelas âncoras de cada imagem, antes de perder as coordenadas."""
    for row in reading.lines:
        line = norm(reading.line_text(row))
        if not re.search(r'\bMATRICULA\b.*\bIMOVEL\b', line):
            continue
        labels = [f for f in row if 'MATRICULA' in norm(f.text)]
        middle = [f for f in row if 'IMOVEL' in norm(f.text)]
        if len(labels) != 1 or len(middle) != 1 or labels[0].x >= middle[0].x:
            continue
        left = labels[0]
        below = [f for r in reading.lines for f in r if left.y < f.y < left.y + 0.22]
        dates = [f for f in below if abs(f.x-left.x)<0.09 and re.search(r'\bDATA\b',norm(f.text))]
        if not dates:
            continue
        bottom = min(f.y for f in dates)
        current = one(f.text for f in below if f.y < bottom and abs(f.x-left.x)<0.085
                      and re.fullmatch(NUM, f.text))
        if not current:
            continue
        yield 'Matrícula '+current
        origins = [f for f in row if f.x > middle[0].x and 'REGISTRO' in norm(f.text)]
        if not origins or not re.search(PREV, line):
            continue
        anchor = origins[0]
        right = [f.text for f in below if abs(f.x-anchor.x)<0.07 and f.y<bottom+anchor.h]
        if (len(right)>=3 and re.fullmatch(NUM,right[0]) and re.fullmatch(BOOK,norm(right[1]))
                and re.fullmatch(LEAF,norm(right[2]))):
            prior = f'Registro anterior {right[0]}, livro {right[1]}, folha {right[2]}'
            if len(right)>3 and re.fullmatch(r'\d{1,3} *[º°] *OF(?:ICIO)?\.?',norm(right[3])):
                prior += ', '+right[3]
            yield prior


@dataclass(frozen=True)
class Origin:
    number: str
    book: str
    leaf: str
    office: str
    reading: str
    city: str = ''
    state: str = ''
    kind: str = ''

    @property
    def key(self):
        return integer(self.number), self.book.replace(' ', '').replace('–','-')

    def describe(self):
        text = f'{self.number}, Livro {self.book}'
        if self.leaf:
            text += ', folha '+self.leaf
        text += f', {self.office}º RI' if self.office else ', ofício anterior a conferir'
        if self.city:
            text += ' de '+self.city+(' - '+self.state if self.state else '')
        if self.kind:
            text += ' · '+self.kind
        return text+' · leitura '+self.reading


def prior_grid(text, reading):
    # Markdown legado sem coordenadas. Exigir o quadro inteiro na mesma tentativa.
    lines = [compact(line) for line in text.splitlines() if line.strip()]
    for i, line in enumerate(lines):
        if not re.search(r'MATRICULA.*IMOVEL.*'+PREV,line):
            continue
        rows = lines[i+1:i+7]
        for j, row in enumerate(rows):
            m = re.search(rf'\bBAIRRO .+? +({NUM})$', row)
            if not m:
                continue
            for k in range(j+1, len(rows)-1):
                book = re.fullmatch(r'\d{1,5}[-A-Z]* +\d{1,5}[-A-Z]* +(\d{1,2} *[-–] *[A-Z]{1,4})',rows[k])
                leaf = re.fullmatch(rf'{NUM} +LOTE +QUADRA +SECAO +({LEAF})', rows[k+1])
                if book and leaf:
                    yield Origin(m[1],book[1],leaf[1],'',reading)


def prior_readings(options):
    found = {}
    for reading, text in options:
        flat = compact(text)
        for m in PRIOR.finditer(flat):
            city, state = place_after(flat[m.end():]) if m[4] else ('', '')
            item = Origin(*m.groups(''), reading, city, state)
            found.setdefault((item.key,item.leaf,item.office,item.city,item.state),item)
        for item in prior_grid(text,reading):
            found.setdefault((item.key,item.leaf,item.office,item.city,item.state),item)
    return list(found.values())


def place_after(suffix):
    place = re.match(r' (?:DA COMARCA )?DE ([A-Z][A-Z \x27]{1,55}?)(?: *[-–/] *([A-Z]{2})\b|[.,;]|$)',suffix)
    return place.groups('') if place else ('','')


def references(text, reading):
    for m in REFERENCE.finditer(text):
        if re.search(PREV+r' *[:–-]? *$', text[:m.start()]):
            continue
        term, number, book, leaf, office = m.groups('')
        city, state = place_after(text[m.end():])
        if term.startswith('TRANSCR'):
            kind = 'transcrição mencionada'
        elif term == 'MATRICULA':
            kind = 'matrícula mencionada'
        elif term == 'INSCRICAO':
            kind = 'inscrição mencionada'
        else:
            kind = 'tipo a conferir'
        yield Origin(number,book,leaf,office,reading,city,state,kind)


def address(text):
    pairs = [(street,number) for number,street in BEFORE.findall(text)]
    pairs += AFTER.findall(text)
    return one(pairs)


def title_dates(texts):
    """Somente datas com contexto de lavratura ou fecho da certidão."""
    dates = {}
    for reading, text in texts:
        for match in re.finditer(r'\b(?:LAVRAD[AO] (?:AOS?|EM)|DATA DA ESCRITURA *:?) +'
                                 r'(\d{1,2}(?:[/.-]\d{1,2}[/.-]| DE [A-Z]+ DE )\d{4})\b',text):
            for value in calendar_dates(match[1]):
                dates.setdefault(('Ato',value),reading)
        match = re.search(r'\bANO D[EO] (\d{4}) AOS? [A-Z ]{1,28}\((\d{1,2})\)'
                          r',? DIAS? DO MES DE ([A-Z]+)',text[:1600])
        if match:
            for value in calendar_dates(f'{match[2]} de {match[3]} de {match[1]}'):
                dates.setdefault(('Ato',value),reading)
        for match in re.finditer(r'\b(?:PRESENTE CERTIDAO|CERTIDAO EMITIDA|DATA DE EMISSAO)'
                                 r'.{0,155}?(\b\d{1,2}(?:[/.-]\d{1,2}[/.-]| DE [A-Z]+ DE )\d{4})\b',text):
            for value in calendar_dates(match[1]):
                dates.setdefault(('Possível emissão da certidão',value),reading)
    return [f'{label} · {value:%d/%m/%Y} · leitura {reading}'
            for (label,value),reading in dates.items()]


@dataclass
class Page:
    ref: tuple
    title: bool
    notary: tuple | None
    cited: list
    prior: list
    code: str
    registry: tuple | None
    street: tuple | None
    plot: tuple | None
    tax: bool
    unsafe: bool
    dates: list

    @property
    def doc(self):
        return self.ref[0], self.ref[1].partition(' · ZIP ')[2]

    def description(self):
        fields = []
        if self.street:
            fields.append(' '.join(self.street))
        if self.plot:
            fields.append(f'lote {self.plot[0]}, quadra {self.plot[1]}')
        return ' · '+', '.join(fields) if fields else ''

    def current(self):
        return f'{int(self.code[7:14]):,}'.replace(',', '.')+f' ({self.code[7:14]} no CNM)'


def parse(ref, raw, check):
    options = list(readings(raw))
    main = options[0][1]
    texts = [(label, compact(value)) for label,value in options]
    primary = texts[0][1]
    title = any(re.search(r'(?m)^[ \t]*(?:CERTIDAO (?:DA |DE )?|TRASLADO (?:DA |DE )?)?ESCRITURA\b',norm(text))
                or ('ESCRITURA' in flat and 'OFICIO DE NOTAS' in flat and 'CERTIDAO' in flat)
                for (_, text), (_, flat) in zip(options,texts))
    notes = {}
    if title:
        for label, text in texts:
            header = REFERENCE.split(text[:850], maxsplit=1)[0]
            for match in NOTES.finditer(header):
                notes.setdefault(match.groups(), label)
    notary = (*next(iter(notes)),next(iter(notes.values()))) if len(notes)==1 else None
    cited = {}
    for label,text in texts:
        for item in references(text,label):
            if item.key[1] != '2' or not item.kind.startswith('matrícula'):
                cited.setdefault((item.key,item.leaf,item.office,item.city,item.state), item)
    code = ''
    if len(check.codes)==1:
        candidate = next(iter(check.codes))
        if 0 in check.codes[candidate] and candidate[6]=='2' and cnm.dv(candidate[:14])==candidate[14:]:
            code = candidate
    prior = prior_readings(options) if code else []
    offices = {cnm.office_key(*fields) for fields in cnm.REGISTRY.findall(main)}
    place = one(item[:2] for item in offices)
    states = {item[2] for item in offices if item[2]}
    registry = (*place, next(iter(states),'')) if place and len(states)<=1 else None
    # O rodapé do cartório não descreve o imóvel.
    description = re.split(r'(?im)^### Leitura da imagem',main)
    street = address(compact(' '.join(description[1:])) if code and len(description)>1 else primary)
    plot = one(PLOT.findall(primary))
    tax = bool(re.search(r'\bIPTU\b', primary) and re.search(r'\b(?:INDICE CADASTRAL|PREFEITURA|GUIA)\b',primary))
    return Page(ref, title, notary, list(cited.values()), prior, code, registry, street, plot, tax,
                check.conflict or bool(check.header_note and not check.header),
                title_dates(texts) if title or 'CERTIDAO' in primary else [])


def individual(raw):
    rows = []
    chunks = re.split(r'(?m)^## Página (\d+) *$',raw)
    pages = [parse((0,n), text, cnm.check_page(text)) for n,text in
             [('1',chunks[0]),*zip(chunks[1::2],chunks[2::2])] if text.strip()]
    deed = any(page.title for page in pages)
    for page in pages:
        prefix = '- Página '+page.ref[1]+' · '
        if deed and page.notary:
            rows.append(prefix+f'Notas · Livro {page.notary[0]}, folha {page.notary[1]} · leitura {page.notary[2]}.')
        if deed:
            rows.extend(prefix+date for date in page.dates)
        if deed:
            for item in page.cited:
                rows.append(prefix+'Referência imobiliária citada na escritura · '+item.describe()+'.')
        if page.prior:
            rows.append(prefix+f'Matrícula no CNM · {page.code[7:14]}, Livro 2.')
            for item in page.prior:
                rows.append(prefix+'Registro anterior citado · '+item.describe()+'.')
    return '## Referências imobiliárias por origem\n\n'+'\n'.join(rows)+'\n\n' if rows else ''


def compare(pages, source, linked, alerts):
    """Compara referências, sem fundir fichas nem propagar titularidade."""
    titles = {page.doc for page in pages if page.title}
    deeds = [p for p in pages if p.doc in titles and p.cited and not p.code]
    sheets = [p for p in pages if p.code]
    rows = []
    for page in sheets:
        for prior in page.prior:
            rows.append(f'- {source(page.ref)} · matrícula {page.current()}, Livro 2'
                        f'{page.description()} — registro anterior citado · {prior.describe()}.')
    for page in pages:
        if any(other.doc == page.doc for other in deeds):
            if page.notary:
                rows.append(f'- {source(page.ref)} · Notas · Livro {page.notary[0]}, folha {page.notary[1]} · leitura {page.notary[2]}.')
            rows.extend(f'- {source(page.ref)} · {date}' for date in page.dates)
    for deed in deeds:
        label = source(deed.ref)
        for origin in deed.cited:
            rows.append(f'- Escritura · {label} — referência citada · {origin.describe()}{deed.description()}.')
            candidates = []
            collisions = set()
            for sheet in sheets:
                if sheet.doc == deed.doc:
                    continue
                current = int(sheet.code[7:14])
                if origin.key[0] == current and origin.key[1] != '2':
                    if sheet.code not in collisions:
                        rows.append(f'- Número coincidente em livros diferentes · {label} '
                                    f'(Livro {origin.book}) e {source(sheet.ref)} '
                                    f'(matrícula {sheet.current()}, Livro 2). '
                                    'Manter as referências separadas.')
                        collisions.add(sheet.code)
                for prior in sheet.prior:
                    if prior.key == origin.key:
                        candidates.append((sheet,prior))
            if not candidates:
                alerts.append(f'- {label} — registro {origin.number}, Livro {origin.book} sem origem comparável no lote. Conferir o quadro de registro anterior.')
                continue
            if len({s.code for s,_ in candidates}) > 1:
                refs = ', '.join(sorted({source(s.ref) for s,_ in candidates}))
                alerts.append(f'- {label} — mais de uma matrícula candidata para {origin.number}, Livro {origin.book} · {refs}. Conferir sem unificar.')
                continue
            sheet, prior = max(candidates,key=lambda pair: (bool(pair[1].city),bool(pair[1].office)))
            target = source(sheet.ref)
            pair = f'{label} e {target}'
            offices = {p.office for _,p in candidates if p.office}
            leaves = {p.leaf for _,p in candidates if p.leaf}
            place = (prior.office,prior.city,prior.state) if prior.city else sheet.registry
            conflict = (any(s.unsafe or len({o.key for o in s.prior}) != 1 for s,_ in candidates)
                        or len({p.city for _,p in candidates if p.city}) > 1
                        or len({p.state for _,p in candidates if p.state}) > 1
                        or len({s.street for s,_ in candidates if s.street}) > 1
                        or len({s.plot for s,_ in candidates if s.plot}) > 1
                        or len({(o.key,o.office,o.city,o.state,o.leaf) for o in deed.cited}) != 1
                        or len(offices)>1 or len(leaves)>1 or (origin.leaf and leaves and origin.leaf not in leaves)
                        or (offices and origin.office not in offices)
                        or (origin.city and place and origin.city != place[1])
                        or (origin.state and place and place[2] and origin.state != place[2])
                        or (deed.plot and sheet.plot and deed.plot != sheet.plot)
                        or (deed.street and sheet.street and deed.street != sheet.street))
            if conflict:
                alerts.append(f'- {pair} — referência {origin.number}, Livro {origin.book} com campos conflitantes ou ambíguos. Não associar sem revisão.')
                continue
            exact_place = bool(place and origin.city and int(origin.office) == int(place[0])
                               and origin.city == place[1])
            physical = bool(deed.street and deed.street == sheet.street and deed.plot and deed.plot == sheet.plot)
            if (not offices or not exact_place) and not physical:
                alerts.append(f'- {pair} — número e livro coincidem, mas faltam evidências da serventia de origem ou da descrição física. Vínculo não confirmado.')
                continue
            qualifier = 'Endereço, lote e quadra coincidem.' if physical else 'Conferir a descrição física.'
            kind = ' Transcrição histórica possível, a conferir.' if re.fullmatch(r'3-[A-Z]+',origin.key[1]) and origin.kind == 'tipo a conferir' else ''
            rows.append(f'- [CONFERIR] Possível vínculo pela origem · {pair} — {origin.number}, Livro {origin.book} '
                        f'citado na matrícula {sheet.current()}. {qualifier}{kind} A menção não comprova o teor do registro anterior.')
            if not offices or not exact_place:
                alerts.append(f'- {pair} — confirmar o ofício e a comarca do registro anterior. A serventia atual pode ser diferente.')
            else:
                linked.update((deed.ref[0], sheet.ref[0]))
            if physical:
                for tax in pages:
                    if tax.tax and tax.street and tax.street[0] == sheet.street[0] and tax.street[1] != sheet.street[1]:
                        alerts.append(f'- Numeração a conferir · {pair} — {sheet.street[0]}, {sheet.street[1]} · '
                                      f'IPTU em {source(tax.ref)} — {tax.street[1]}. Confirmar endereço e unidade da guia sem presumir renumeração.')
    return list(dict.fromkeys(rows))
