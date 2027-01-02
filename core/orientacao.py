"""Giro horário da cópia de trabalho após o EXIF, antes das releituras."""
import re
import subprocess
from statistics import median


def direction(values):
    # Ignorar fragmentos na mesma linha. Exigir progressão ao longo da folha.
    steps = [b-a for a,b in zip(values,values[1:]) if abs(b-a) >= .008]
    if len(steps) < 3 or abs(values[-1]-values[0]) < .15:
        return 0
    sign = 1 if values[-1] > values[0] else -1
    return sign if sum(s*sign > 0 for s in steps) >= .85*len(steps) else 0


def vision_angle(rows, size):
    """Usar a ordem nativa antes de ordenar por y. None indica dúvida."""
    blocks = [r for r in rows if len(r['text'].strip()) >= 5]
    if len(blocks) < 4:
        return 0
    # Em texto deitado a altura da caixa passa a medir o comprimento da linha.
    width,height = size
    tall = [r for r in blocks if r['h'] >= .14
            and r['h']*height > 2*r.get('span',0)*width]
    if len(tall) >= max(4, .65*len(blocks)):
        across = direction([r['x'] for r in tall])
        return {1:90, -1:270}.get(across)
    if median(r['h'] for r in blocks) < .1 and direction([r['y'] for r in blocks]) == -1:
        return 180
    return 0


def probe(im):
    """O modo OSD avalia as quatro direções em uma miniatura, sem transcrever."""
    thumb = im.convert('L')
    thumb.thumbnail((1400,1400))
    data = b'P5\n%d %d\n255\n' % thumb.size + thumb.tobytes()
    try:
        result = subprocess.check_output(
            ['tesseract','stdin','stdout','--psm','0'], input=data,
            stderr=subprocess.DEVNULL, timeout=5).decode('ascii','ignore')
    except (OSError,subprocess.SubprocessError):
        return None
    angle = re.search(r'^Rotate: (0|90|180|270)\r?$',result,re.M)
    confidence = re.search(r'^Orientation confidence: (\d+(?:\.\d+)?)',result,re.M)
    if angle and confidence and float(confidence[1]) >= 8:
        return int(angle[1])
    return None


def choose(im, rows, first):
    """Vision conserva a ordem de leitura. Nos demais casos usar a primeira TSV."""
    if first is None:
        angle = vision_angle(rows,im.size)
        if angle is not None:
            return angle
    else:
        words = [f for line in first.lines for f in line if len(f.text) >= 3 and f.w]
        w,h = im.size
        vertical = sum(f.h*h > 1.6*f.w*w for f in words)
        suspect = (len(words) >= 6 and vertical > len(words)/2 or
                   len(first.lines) >= 3 and (first.confidence or 0) < 55 or
                   sum(r['h'] >= .14 for r in rows) >= 4)
        if not suspect:
            return 0
    return probe(im)


def rotate_regions(rows, angle):
    """Reprojetar caixas normalizadas (esquerda, centro vertical) sem novo OCR."""
    result = []
    for row in rows:
        w, h = row['span'], row['h']
        x, y = row['x'] + w/2, row['y']
        if angle == 90:
            x, y, w, h = 1-y, x, h, w
        elif angle == 270:
            x, y, w, h = y, 1-x, h, w
        elif angle == 180:
            x, y = 1-x, 1-y
        result.append(dict(row, x=x-w/2, y=y, span=w, w=w, h=h))
    return result


def lost_text(native, other):
    """Evitar que ruído após o giro vença só por saturar a contagem de palavras."""
    if (other.confidence or 0) >= 50:
        return False
    def words(reading):
        return len(set(re.findall(r'\b[^\W\d_]{4,}\b',reading.text.casefold())))
    count = words(native)
    return count >= 40 and count > 1.5 * words(other)


def margin_break(reading):
    """Isolar visualmente um cabeçalho na borda sem descartar sua transcrição."""
    if len(reading.lines) < 6:
        return 0
    centers = [median(f.y for f in line) for line in reading.lines[:4]]
    for i, (a, b) in enumerate(zip(centers, centers[1:]), 1):
        if centers[0] <= .045 and a <= .075 and b-a >= .1:
            return i
    return 0
