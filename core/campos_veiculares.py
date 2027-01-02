"""Releitura local de campos veiculares. As alternativas nunca substituem a fonte."""
from pathlib import Path
import json
import re
import subprocess

import numpy as np
from PIL import ImageFilter, ImageOps

import cpfcheck
import forms
import renavam
import veiculos
from quality import norm

CPF = re.compile(r'\bC\.?P\.?F\b')
CNPJ = re.compile(r'\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b')
REN = re.compile(r'\bRENAVAM\b')
CROP = re.compile(r'<details><summary>Recorte veicular · CPF · ([^<]+)</summary>\s*'
                  r'~~~~text\s*CPF: ([0-9]{11})\s*~~~~\s*</details>')


def targets(raw):
    """Só repetir campos sem uma leitura utilizável. Não tentar adivinhar um CNPJ."""
    main = forms.plain(raw)
    if not veiculos.classify(main):
        return set()
    text = norm(main)
    fields = set()
    if REN.search(text) and not any(renavam.valid(item.number) for item in renavam.readings(raw)):
        fields.add('RENAVAM')
    numbers = [n for n,marked in cpfcheck.scan(main).items() if marked]
    if not CNPJ.search(text) and (CPF.search(text) or numbers):
        if not any(cpfcheck.valid(n) for n in numbers):
            fields.add('CPF')
    return fields


def missing(raw, location):
    """Avisos adicionais para rótulos sem número. Os DVs inválidos já têm alerta."""
    fields = targets(raw)
    if 'RENAVAM' in fields and not any(renavam.readings(raw)):
        yield f'{location} · RENAVAM identificado sem leitura numérica confiável. Confira o original.'
    if 'CPF' in fields and not any(cpfcheck.scan(forms.plain(raw)).values()):
        yield f'{location} · CPF sem número completo na leitura principal. Confira o original.'


def preferred_cpf(raw):
    """Apenas leituras observadas. O cálculo não cria nem corrige algarismos."""
    main = [n for n,marked in cpfcheck.scan(forms.plain(raw)).items() if marked]
    if len(main)!=1 or cpfcheck.valid(main[0]):
        return None
    valid = {n for _,n in CROP.findall(raw) if cpfcheck.valid(n)}
    if len(valid)==1:
        candidate = valid.pop()
        if sum(a!=b for a,b in zip(main[0],candidate))==1:
            return candidate


def cpf_rows(raw, location):
    if 'Recorte veicular · CPF' not in raw:
        return
    main = [n for n,marked in cpfcheck.scan(forms.plain(raw)).items() if marked]
    candidates = {}
    for source,number in CROP.findall(raw):
        candidates.setdefault(number,[]).append(source)
    preferred = preferred_cpf(raw)
    for number,sources in candidates.items():
        status = 'compatíveis' if cpfcheck.valid(number) else 'incompatíveis'
        display = f'{number[:3]}.{number[3:6]}.{number[6:9]}-{number[9:]}'
        note = ''
        if len(main)==1:
            positions = [i for i,(a,b) in enumerate(zip(main[0],number),1) if a!=b]
            if len(positions)==1:
                note = f' Diferença no {positions[0]}º algarismo em relação à leitura principal.'
        if number==preferred:
            note += ' [PROVÁVEL] Candidato preferencial pelo cálculo, sem vínculo automático.'
        yield (f'- {location} · CPF no recorte `{display}` — dígitos {status}. '
               +' / '.join(sources)+'.'+note+' Confira no original antes de usar.')


def report(raw):
    parts = re.split(r'(?m)^## Página (\d+)[ \t]*$',raw)
    pages = zip(parts[1::2],parts[2::2]) if len(parts)>1 else [('1',raw)]
    for page,body in pages:
        location = 'Página '+page
        yield from missing(body,location)
        for row in cpf_rows(body,location):
            yield row.removeprefix('- ')


def region(reading,field):
    """Posição relativa ao rótulo e ao início do valor da linha seguinte."""
    anchors = []
    for line in reading.lines:
        for fragment in line:
            text = norm(fragment.text)
            if (REN.search(text) if field=='RENAVAM' else CPF.search(text) or 'CNPJ' in text):
                anchors.append(fragment)
    if len(anchors)!=1:
        return None
    label = anchors[0]
    width,height = reading.size
    h = label.h*height
    if h<6 or label.h>.09:
        return None
    below = [f for line in reading.lines for f in line
             if .65*label.h < f.y-label.y < 3*label.h
             and abs(f.x-label.x)*width < 10*h and len(f.text.strip())>=3]
    span = (13 if field=='RENAVAM' else 17)*h
    if not below:
        # Um campo sem fragmentos ainda pode ter o título centrado na borda.
        center = (label.x+(label.w or .55*len(label.text)*h/width)/2)*width
        y = label.y*height+1.6*h
        if center<span/2 or center+span/2>width or y+h>height:
            return None
        return center-span/2,y-.8*h,center+span/2,y+.85*h
    value = min(below,key=lambda f:abs(f.x-label.x)*width+(f.y-label.y)*height)
    if re.search(r'\b(?:NOME|ENDERECO|CHASSI|PROPRIETARIO|MARCA|PLACA|COMBUSTIVEL)\b',norm(value.text)):
        return None
    x,y = value.x*width,value.y*height
    right = min([x+span,width]+[f.x*width-.15*h for line in reading.lines for f in line
                if abs(f.y-value.y)<.5*label.h and f.x*width>x+span*.75])
    return max(0,x-.35*h),max(0,y-.80*h),right,min(height,y+.85*h)


def enhance(crop,percent):
    # Separar os traços escuros da trama e reconectar pontos de impressões fracas.
    gray = crop.convert('L')
    gray = gray.resize((round(gray.width*88/gray.height),88))
    cutoff = np.percentile(np.asarray(gray),percent)
    ink = gray.point(lambda v:255 if v>cutoff else 0)
    joined = ink.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(3))
    return ImageOps.expand(joined,16,255)


def read_crop(path,helper,*,vin=False,single=False):
    if not (single and helper):
        try:
            text = subprocess.check_output(['tesseract',path,'stdout','-l','eng','--psm','7' if vin else '13',
                '-c','tessedit_char_whitelist=0123456789'+('ABCDEFGHIJKLMNOPQRSTUVWXYZ/' if vin else '')],text=True,stderr=subprocess.DEVNULL,timeout=8)
            yield 'Tesseract',text
        except (OSError,subprocess.SubprocessError):
            pass
    if helper:
        try:
            rows = json.loads(subprocess.check_output([helper,path],stderr=subprocess.DEVNULL,timeout=8))
            yield 'Apple Vision',' '.join(row['text'] for row in rows)
        except (OSError,ValueError,KeyError,subprocess.SubprocessError):
            pass


def recover(raw,images,folder,helper):
    """No máximo dois contrastes por campo. Manter as coordenadas do motor de origem."""
    out = []
    for field in sorted(targets(raw)):
        for reading,image in images:
            if not reading.lines or reading.size!=image.size:
                continue
            box = region(reading,field)
            if box:
                break
        else:
            continue
        crop = image.crop(box)
        path = Path(folder)/'campo.png'
        candidates = {}
        for percent in (8,10):
            enhance(crop,percent).save(path)
            for engine,text in read_crop(path,helper):
                number = re.sub(r'[.\s-]','',text)
                lengths = (9,11) if field=='RENAVAM' else (11,)
                if len(number) in lengths and re.fullmatch('[0-9]+',number) and len(set(number))>1:
                    candidates.setdefault(number,[]).append(f'{engine} {percent}%')
        for number,sources in candidates.items():
            out.append(forms.fold(field+': '+number,
                       'Recorte veicular · '+field+' · '+' / '.join(sources)))
    return ''.join(out)
