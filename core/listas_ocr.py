"""Listas datadas em três colunas. Trabalha só com as regiões já reconhecidas."""
from bisect import bisect_left
from dataclasses import dataclass, replace
from datetime import date as calendar_date
from math import cos, radians, sin
from statistics import median
import re

import leitura
from tabelas import cell

# Formato é uma pista de posição. Não validar nem corrigir o conteúdo aqui.
DATE = re.compile(r'\d{1,4}\s*[./-]\s*(?:\d{1,2}|[a-zA-Z]{3})\s*[./-]\s*\d{2,4}[./]?')
DATE_HINT = re.compile(r'\d[./-]\s*\d{1,2}\s*[./-]\s*\d{2}')
LETTERS = re.compile(r'[^\W\d_]{2,}')


@dataclass
class Panel:
    left: float
    right: float
    split: float
    pitch: float
    records: list
    loose: list


def near(ys, y, radius):
    i = bisect_left(ys, y)
    hits = [j for j in (i-1,i) if 0 <= j < len(ys) and abs(y-ys[j]) <= radius]
    return hits[0] if len(hits)==1 else None


def date_columns(parts):
    # A borda esquerda pode variar em páginas fotografadas em perspectiva.
    dates = sorted((f for f in parts if DATE.fullmatch(f.text.strip())),
                   key=lambda f: f.x)
    clusters = []
    for f in dates:
        if not clusters or f.x-clusters[-1][0].x > .085:
            clusters.append([])
        clusters[-1].append(f)
    return [c for c in clusters if len(c) >= 3]


def panel(parts, dates, left, right):
    start = median(f.x for f in dates)
    edge = median(f.x+f.w for f in dates)
    # Aceitar datas incompletas só na faixa já estabelecida por várias datas.
    anchors = sorted((f for f in parts if abs(f.x-start) < .06 and
                      f.x+f.w <= edge+.035 and sum(c.isdigit() for c in f.text) >= 4),
                     key=lambda f:f.y)
    ys = [f.y for f in anchors]
    if len(ys) < 3:
        return None
    gaps = [b-a for a,b in zip(ys,ys[1:])]
    pitch = median(gaps)
    if pitch <= 0 or min(gaps) < .45*pitch or sum(.6*pitch < g < 1.6*pitch for g in gaps) < .55*len(gaps):
        return None
    # Procurar o maior corredor entre inícios de campos, sem partir palavras.
    tail = [f for f in parts if f.x >= edge-.005 and f.y >= ys[0]-.5*pitch
            and f.y <= ys[-1]+.5*pitch and LETTERS.search(f.text)]
    xs = sorted(f.x for f in tail)
    if len(xs) < 6:
        return None
    span = max(f.x+f.w for f in tail)-start
    corridors = [(a,b) for a,b in zip(xs[2:-3],xs[3:-2]) if b-start >= .5*span]
    if not corridors:
        return None
    a,b = max(corridors,key=lambda pair:pair[1]-pair[0])
    if b-a < .075*span or a < edge:
        return None
    split = (a+b)/2
    records = [[[f],[],[]] for f in anchors]
    loose = []
    seen = set(anchors)
    for f in parts:
        if f in seen:
            continue
        i = near(ys,f.y,.47*pitch)
        # Não atravessar uma lacuna nem repartir um bloco que cobre duas colunas.
        if (i is None or f.x < edge-.005 or
                f.x < split and f.x+f.w > b+.012):
            loose.append(f)
            continue
        records[i][1 if f.x < split else 2].append(f)
    for row in records:
        for field in row[1:]:
            field.sort(key=lambda f:(f.y,f.x))
            if len(field)>1:
                if field[-1].y-field[0].y < pitch*.32:
                    field.sort(key=lambda f:f.x)
                elif any(f.h > pitch for f in field):
                    loose.extend(field)
                    field.clear()
    return Panel(left,right,split,pitch,records,loose)


def layout(reading):
    if not reading.lines or len(reading.lines) > 2000:
        return []
    text = reading.text
    if not DATE_HINT.search(text) or len(DATE.findall(text)) < 3:
        return []
    parts = [f for line in reading.lines for f in line]
    if len(parts)>5000 or not all(f.w for f in parts):
        return []
    columns = date_columns(parts)
    if len(columns) not in (1,2):
        return []
    # Uma segunda série curta não deve acabar na última coluna da primeira.
    if len(columns)==1 and any(DATE.fullmatch(f.text) and
            abs(f.x-columns[0][0].x)>.2 for f in parts):
        return []
    cuts = [0.]
    if len(columns) == 2:
        x = min(f.x for f in columns[1])
        if x-max(f.x for f in columns[0]) < .25:
            return []
        # A margem anterior à segunda coluna de datas deve estar vazia.
        end = max((f.x+f.w for f in parts if f.x < x-.025 and f.x+f.w < x),default=0)
        if end == 0 or x-end < .008:
            return []
        cuts.append((end+x)/2)
    cuts.append(1.)
    result = []
    for dates,left,right in zip(columns,cuts,cuts[1:]):
        local = [f for f in parts if left <= f.x and f.x+f.w <= right+.0001]
        area = panel(local,dates,left,right)
        if not area:
            return []
        complete = sum(all(col and LETTERS.search(content(col)) for col in row[1:])
                       for row in area.records)
        if complete < max(3,len(area.records)*.3):
            return []
        area.loose.extend(f for f in parts if left <= f.x < right and f.x+f.w > right+.0001)
        result.append(area)
    return result


def content(column):
    return ' '.join(f.text for f in column)


def rank(panels):
    # Priorizar registros completos. Não premiar fragmentação ou simples volume.
    rows = [row for area in panels for row in area.records]
    complete = sum(DATE.fullmatch(row[0][0].text.strip()) is not None and
                   all(LETTERS.search(content(c)) for c in row[1:]) for row in rows)
    return (complete, sum(bool(c) for row in rows for c in row[1:]))


def select(readings, scores):
    choices = []
    for i,reading in enumerate(readings):
        text = reading.text
        if (len(set(leitura.FIELDS.findall(leitura.norm(text)))) >= 2
                or re.search(r'\bCPF\b|\b\d{3}\.\d{3}\.\d{3}-\d{2}\b',text,re.I)
                or leitura.technical_signals(text)[1] >= 3):
            return None
        panels = layout(reading)
        if panels:
            choices.append((i,panels))
    if not choices:
        return None
    return max(choices,key=lambda pair:(rank(pair[1]),scores[pair[0]]))


def unskew(reading, size, degrees):
    """Desfazer a inclinação do cinza em torno do centro da imagem expandida."""
    w,h = reading.size
    width,height = size
    c,s = cos(radians(degrees)),sin(radians(degrees))

    def project(f):
        if not f.w:
            return f
        x,y = (f.x+f.w/2-.5)*w,(f.y-.5)*h
        span = (c*f.w*w+abs(s)*f.h*h)/width
        return replace(f,x=.5+(c*x-s*y)/width-span/2,y=.5+(s*x+c*y)/height,
                       w=span,h=(abs(s)*f.w*w+c*f.h*h)/height)

    return replace(reading,size=size,lines=tuple(tuple(map(project,line)) for line in reading.lines))


def region(reading, area):
    """Indexar por proximidade à data da mesma página, nunca por número de linha."""
    ys = [row[0][0].y for row in area.records]
    edge = median(row[0][0].x+row[0][0].w for row in area.records)
    result = [[[],[],[]] for _ in ys]
    ambiguous = set()
    for line in reading.lines:
        for f in line:
            if not f.w or f.x < area.left or f.x+f.w > area.right+.0001:
                continue
            i = near(ys,f.y,area.pitch*.38)
            if i is None:
                continue
            col = 0 if f.x < edge else 1 if f.x < area.split else 2
            if (f.h > area.pitch or col == 0 and f.x+f.w > edge+.03
                    or col == 1 and f.x+f.w > area.split+.035):
                ambiguous.add(i)
            result[i][col].append(f)
    for i in ambiguous:
        result[i] = [result[i][0],[],[]]
    for row in result:
        for col in row:
            col.sort(key=lambda f:f.x)
    return result


def same_date(a,b):
    # Ignorar apenas zeros de preenchimento e separadores. Não inferir século.
    def fields(text):
        return [int(x) if x.isdecimal() else x for x in re.findall(r'\d+|[^\W\d_]+',text.casefold())]
    return fields(a)==fields(b)


def invalid_date(text):
    parts = re.findall(r'\d+',text)
    if len(parts)!=3:
        return False
    d,m,y = map(int,parts)
    if len(parts[0])==4:
        d,y = y,d
    try:
        calendar_date(y if y>=100 else 2000+y,m,d)
    except ValueError:
        return True
    return False


def source(reading):
    return reading.engine+' · '+reading.variant


def reliable(field):
    return bool(field) and all((f.confidence or 0)>=60 for f in field)


def combine(row, candidates, pitch):
    """Escolher uma linha inteira ou expor alternativas locais, sem montar nomes."""
    values = [content(c) for c in row]
    notes = []
    if DATE.fullmatch(values[0]) and invalid_date(values[0]):
        notes.append('Data inválida — '+cell(values[0])+' (base). Conferir.')
    replacement = None
    for reading,other in candidates:
        date,name,place = map(content,other)
        origin = source(reading)
        possible = [f for f in other[0] if DATE.fullmatch(f.text)]
        if len(possible)==1 and DATE.fullmatch(values[0]) and not same_date(possible[0].text,values[0]):
            reason = 'Data inválida' if invalid_date(possible[0].text) else 'Data divergente'
            notes.append(reason+' — '+cell(values[0])+' × '+cell(possible[0].text)+' ('+origin+'). Conferir.')
            continue
        # Exigir duas âncoras coincidentes na mesma faixa e a linha completa.
        if (date == values[0] and DATE.fullmatch(date) and not invalid_date(date)
                and LETTERS.search(name) and LETTERS.search(place) and not re.search(r"\d",name+place)
                and (not values[1] and place == values[2] or not values[2] and name == values[1])
                and all(reliable(c) for c in other)
                and all(abs(f.y-row[0][0].y) <= .25*pitch for c in other for f in c)):
            replacement = ([date,name,place],origin)
        # Uma grafia próxima é evidência para revisão, não correção automática.
        for k in (1,2):
            base,alt = row[k],other[k]
            if not base or not reliable(alt) or reliable(base):
                continue
            a,b = values[k],content(alt)
            if (a.casefold() != b.casefold() and
                    len(set(LETTERS.findall(a.casefold())) & set(LETTERS.findall(b.casefold()))) >= 2 and
                    abs(base[0].x-alt[0].x)<.025 and
                    abs(base[0].y-alt[0].y)<.35*pitch):
                notes.append(f'Coluna {k+1} — alternativa {cell(b)} ({origin})')
    if replacement:
        return replacement[0],['Linha completa de '+replacement[1],*notes]
    return values,notes


def render(readings, index, panels):
    base = readings[index]
    title = '## Listas por posição'
    output = [title,'',f'> Base — {source(base)}. Confira a grafia e o alinhamento. '
              'O traço indica leitura ausente ou posição incerta. As linhas são referências visuais, não uma contagem de pessoas.','']
    # Apenas o primeiro cinza e o motor nativo usam a mesma preparação.
    # Não alinhar recortes ou tratamentos com transformações diferentes.
    others = [r for r in readings[:2] if r is not base and r.size == base.size] if index < 2 else []
    for j,area in enumerate(panels):
        side = ('esquerda','direita')[j] if len(panels)==2 else 'única'
        output += ['#### Região '+side,'','| Data (OCR) | Coluna 2 | Coluna 3 |','|---|---|---|']
        matches = [(r,region(r,area)) for r in others]
        notes = []
        for i,row in enumerate(area.records):
            values,issues = combine(row,[(r,rows[i]) for r,rows in matches],area.pitch)
            output.append('| '+' | '.join(map(cell,values))+' |')
            notes.extend(f'- Linha {i+1} · {msg}' for msg in issues)
        output.append('')
        if notes:
            output.extend(notes+[''])
        if area.loose:
            output.append('**Sem associação segura** · Possíveis cabeçalhos ou colunas unidas.\n')
            output.extend('- '+cell(f.text) for f in sorted(area.loose,key=lambda f:f.y))
            output.append('')
    return '\n'.join(output).strip()
