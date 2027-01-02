"""Blocos de uma foto a partir das caixas já lidas. Sem recortar ou repetir OCR."""
from datetime import datetime
import re

import ocr_reading
from quality import norm

LEFT = 'Protocolo à esquerda'
RIGHT = 'Protocolo à direita'
MAIN = 'Folha principal provável'
SIDE = 'Outra folha possível'
UNKNOWN = 'Origem incerta'
DATE = re.compile(r'\b\d{1,2}/\d{1,2}/\d{4}\b')


def comparison_text(text):
    """Normalizar apenas datas válidas na cópia usada para comparar protocolos."""
    def padded(match):
        try:
            return datetime.strptime(match[0], '%d/%m/%Y').strftime('%d/%m/%Y')
        except ValueError:
            return match[0]
    return DATE.sub(padded, text)


def groups(reading, classify):
    blocks = {}
    for line in reading.lines:
        parts = {}
        for f in line:
            parts.setdefault(classify(f), []).append(f)
        for key, fragments in parts.items():
            blocks.setdefault(key, []).append(reading.line_text(sorted(fragments, key=lambda f: f.x)))
    return {key: '\n'.join(lines) for key, lines in blocks.items()}


def split_at(reading, cut):
    def side(f):
        if f.w and f.x + f.w <= cut:
            return LEFT
        if f.w and f.x >= cut:
            return RIGHT
        return UNKNOWN
    return groups(reading, side)


def protocols(reading, boxes):
    titles = sorted((f for f in boxes if re.search(r'\bPROTOCOLO\b', norm(f.text))),
                    key=lambda f: f.x)
    if len(titles) != 2:
        return None
    a, b = titles
    if b.x - a.x < .25 or abs(a.y - b.y) > .08 or a.x + a.w >= b.x:
        return None
    # Um título curto pode terminar muito antes da borda do papel.
    # Limitar o recuo em relação ao início do segundo protocolo.
    gap = b.x - a.x
    boundary = b.x - .08 * gap
    cut = max((a.x + a.w + b.x) / 2, boundary)
    blocks = split_at(reading, cut)
    for key in (LEFT, RIGHT):
        text = norm(blocks[key])
        if not all(len(re.findall(pattern, text)) == 1 for pattern in (
                r'\bCTR\s*\d+', r'\b\d{2}[.:]\d{2}[.:]\d{2}\b', r'R\s*\$\s*[\d.]+,\d{2}')):
            return None
    return blocks, cut


def vertical(f):
    return f.h >= .04 and f.w < .65 * f.h


def annotated_list(reading, boxes):
    turned = [f for f in boxes if vertical(f)]
    if len(turned) < 3 or not any(re.search(r'\b(?:PAGINA|ASSINATURA)\b', norm(f.text))
                                  for f in turned):
        return None
    values = [f for f in boxes if not vertical(f) and
              re.search(r'\b\d{1,3}[.,]?\d{3}\s*$', f.text)]
    if len(values) < 4 or max(f.y for f in values) - min(f.y for f in values) < .15:
        return None
    # Texto ao lado da coluna numérica pode estar em outra folha.
    edge = max(f.x + f.w for f in values)
    def classify(f):
        if vertical(f):
            return SIDE
        if f.x + f.w > edge + .05:
            return UNKNOWN
        return MAIN
    return groups(reading, classify)


def tilted_receipt(reading, boxes):
    totals = [f for f in boxes if 'TOTAL DE EMOLUMENTOS' in norm(f.text)]
    notes = [f for f in boxes if re.match(r'OBS\b', norm(f.text))]
    if len(totals) != 1 or len(notes) != 1:
        return None
    total, note = totals[0], notes[0]
    if note.y - total.y < .06 or total.w < .2:
        return None
    # Estimar a margem inclinada por dois inícios de linha da mesma faixa.
    slope = (note.x - total.x) / (note.y - total.y)
    if not -.95 < slope < -.2:
        return None
    def classify(f):
        start = total.x + (f.y - total.y) * slope
        if vertical(f):
            return SIDE
        if f.x + f.w < start - .01:
            return 'Margem esquerda · outra folha possível'
        if f.x > start + total.w and f.x + f.w > .9:
            return 'Margem direita · outra folha possível'
        if f.x >= start - .035 and f.x < start + total.w and f.x + f.w < .9:
            return MAIN
        return UNKNOWN
    blocks = groups(reading, classify)
    if (len(blocks.get(MAIN, '').splitlines()) >= 5
            and 'RECIBO' in norm(blocks[MAIN])
            and any(key.startswith('Margem') and text.count('\n') >= 2
                    for key, text in blocks.items())):
        return blocks


def with_widths(reading, rows):
    if rows and all('span' in row for row in rows):
        return ocr_reading.from_regions(reading.engine,
                    [dict(row, w=row['span']) for row in rows], reading.size)
    return reading


def separate(reading, rows=None):
    text = norm(reading.text)
    if not any(word in text for word in ('PROTOCOLO', 'EMOLUMENTOS', 'PAGINA', 'ASSINATURA')):
        return None
    reading = with_widths(reading, rows)
    boxes = [f for line in reading.lines for f in line]
    if not boxes or any(not f.w for f in boxes):
        return None
    if 'PROTOCOLO' in text:
        return protocols(reading, boxes)
    blocks = tilted_receipt(reading, boxes) if 'EMOLUMENTOS' in text else None
    blocks = blocks or annotated_list(reading, boxes)
    if blocks:
        return blocks, None


def render(blocks):
    order = [LEFT, RIGHT, MAIN, SIDE, *(k for k in blocks if k.startswith('Margem')), UNKNOWN]
    return '\n\n'.join('### ' + key + '\n\n' + blocks[key] for key in order if key in blocks)
