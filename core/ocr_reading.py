"""Representação local de uma tentativa de OCR em uma imagem ou recorte."""
from dataclasses import dataclass
from math import isfinite
from statistics import mean


@dataclass(frozen=True, slots=True)
class Fragment:
    text: str
    confidence: float | None  # 0 a 100, sem calibração entre motores
    x: float  # borda esquerda, fração da largura da imagem processada
    y: float  # centro vertical, fração da altura
    h: float
    w: float | None = None  # o auxiliar Vision antigo não informa largura


@dataclass(frozen=True, slots=True)
class Reading:
    engine: str
    variant: str
    size: tuple[int,int]
    lines: tuple[tuple[Fragment,...],...]
    separator: str

    def line_text(self, line):
        return self.separator.join(f.text for f in line)

    @property
    def text(self):
        return '\n'.join(self.line_text(line) for line in self.lines)

    @property
    def confidence(self):
        scores=[f.confidence for line in self.lines for f in line if f.confidence is not None]
        return mean(scores) if scores else None

    def candidate(self):
        return self.text,self.confidence or 0


def confidence(value,scale):
    try:
        score=float(value)
    except (TypeError,ValueError):
        return None
    return score*scale if isfinite(score) and 0<=score<=100/scale else None


def unit(value):
    v=float(value)
    if not isfinite(v):
        raise ValueError('Coordenada inválida')
    return max(0.,min(1.,v))


def from_regions(engine,rows,size, *, rotated=False):
    """Vision e RapidOCR já fornecem coordenadas relativas à imagem."""
    fragments=[]
    for row in rows:
        try:
            text=row['text']
            if not isinstance(text,str) or not text.strip():
                continue
            fragments.append(Fragment(text,confidence(row.get('confidence'),100),
                unit(row['x']),unit(row['y']),unit(row['h']),
                unit(row['w']) if row.get('w') is not None else None))
        except (KeyError,TypeError,ValueError):
            continue
    lines=[]
    for f in sorted(fragments,key=lambda f:f.y):
        # Caixas de linhas manuscritas inclinadas podem se tocar após o giro.
        # Trechos que ocupam a mesma faixa horizontal não são colunas vizinhas.
        if (not lines or f.y-lines[-1][0].y>f.h*.5 or
                (rotated and f.w and any(g.w and
                 min(g.x+g.w,f.x+f.w)-max(g.x,f.x) > .25*min(f.w,g.w)
                 for g in lines[-1]))):
            lines.append([])
        lines[-1].append(f)
    ordered=tuple(tuple(sorted(line,key=lambda f:f.x)) for line in lines)
    return Reading(engine,'principal',size,ordered,'  ')


def from_tsv(data,variant,size):
    """Manter a ordem do Tesseract e os limites da imagem de cada tentativa."""
    width,height=size
    lines={}
    for row in data.splitlines()[1:]:
        a=row.split('\t',11)
        if len(a)!=12 or not a[11].strip():
            continue
        try:
            x,y,w,h=map(int,a[6:10])
        except ValueError:
            continue
        f=Fragment(a[11],confidence(a[10],1),unit(x/width),unit((y+h/2)/height),
                   unit(h/height),unit(w/width))
        lines.setdefault(tuple(a[1:5]),[]).append(f)
    return Reading('Tesseract',variant,size,tuple(map(tuple,lines.values())),' ')
