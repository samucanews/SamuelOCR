"""Tabelas auxiliares por alinhamento, sem modificar a transcrição."""
from statistics import median
import re
import cnhcheck
from ocr_reading import from_regions


def pdf_reading(page):
    w,h=page.width,page.height
    words=[dict(text=f['text'],x=f['x0']/w,y=(f['top']+f['bottom'])/(2*h),
                w=(f['x1']-f['x0'])/w,h=(f['bottom']-f['top'])/h)
           for f in page.extract_words()]
    return from_regions('PDF',words,(w,h))


def grid(rows,space):
    # Só separar colunas quando houver um corredor vazio em todas as linhas.
    spans=sorted((f.x,f.x+f.w) for row in rows for f in row)
    right=0
    cuts=[]
    for left,end in spans:
        if right and left-right>=space:
            cuts.append((left+right)/2)
        right=max(right,end)
    count=len(cuts)+1
    if not 2<=count<=16:
        return []
    data=[]
    for row in rows:
        cells=[[] for _ in range(count)]
        for f in row:
            cells[sum(f.x>c for c in cuts)].append(f.text.strip())
        data.append([' '.join(cell) for cell in cells])
    if any(sum(bool(v) for v in col)<max(2,len(rows)*.5) for col in zip(*data)):
        return []
    if sum(sum(bool(v) for v in row)>=2 for row in data)<max(3,len(rows)*.7):
        return []
    return data


def blocks(reading):
    words=sorted((f for line in reading.lines for f in line if f.h>0),key=lambda f:f.y)
    if len(words)<6 or any(not f.w for f in words):
        return
    height=median(f.h for f in words)
    space=max(.022,1.35*height*reading.size[1]/reading.size[0])
    rows=[]
    for f in words:
        if not rows or f.y-rows[-1][0].y>height*.6:
            rows.append([])
        rows[-1].append(f)
    group=[]
    previous=None
    for row in rows:
        row.sort(key=lambda f:f.x)
        y=median(f.y for f in row)
        separated=any(b.x-a.x-a.w>=space for a,b in zip(row,row[1:]))
        if group and (y-previous>height*4.5 or not separated and
                      (len(row)>1 or row[0].w>.4)):
            if len(group)>=3:
                yield grid(group,space)
            group=[]
        if separated or group:
            group.append(row)
        previous=y
    if len(group)>=3:
        yield grid(group,space)


def cell(text):
    if not text:
        return '—'
    return re.sub(r'([\\|`*\[\]_])',r'\\\1',text.replace('<','&lt;').replace('>','&gt;'))


def render(readings):
    if not readings or cnhcheck.recognized(readings[0].text):
        return ''
    for reading in readings:
        tables=[data for data in blocks(reading) if data]
        if not tables:
            continue
        lines=['## Tabelas reconstruídas','',
               f'> Fonte — {reading.engine} · {reading.variant}. Confira o alinhamento no original. O traço indica uma célula sem leitura.']
        for i,data in enumerate(tables,1):
            n=len(data[0])
            lines.extend(['',f'#### Tabela {i}','','| '+' | '.join(f'Coluna {j+1}' for j in range(n))+' |',
                          '|'+'---|'*n])
            lines.extend('| '+' | '.join(map(cell,row))+' |' for row in data)
        return '\n'.join(lines)
    return ''
