"""Releitura localizada de grafias incertas em formulários veiculares."""
from collections import defaultdict
from pathlib import Path
import json
import subprocess

import campos_veiculares
import forms
from quality import norm
import veiculos
from vinculos_veiculares import parties, name_value


def locate(reading,name):
    """Exigir correspondência única, inclusive se o OCR separou a razão social."""
    matches = []
    for line in reading.lines:
        for i in range(len(line)):
            words = []
            for j,last in enumerate(line[i:],i):
                words.extend(last.text.split())
                text = norm(' '.join(words))
                if text==norm(name):
                    matches.append(line[i:j+1])
                    break
                if not norm(name).startswith(text+' '):
                    break
    if len(matches)==1:
        return matches[0]


def box(fragments,size,narrow):
    first,last = fragments[0],fragments[-1]
    w,h = size
    height = max(f.h for f in fragments)*h
    if height<6 or height>h*.1:
        return
    # Vision antigo não informa largura. Limitar a estimativa à última região.
    left,scale,margin = (.12,.72,.81) if narrow else (.3,.82,.68)
    right = last.x*w+(last.w*w if last.w else scale*len(last.text)*height)
    x0 = max(0,first.x*w-left*height)
    x1 = min(w,right+.3*height)
    if x1-x0>height:
        return x0,max(0,(first.y-margin*first.h)*h),x1,min(h,(first.y+margin*first.h)*h)


def read(path,helper):
    try:
        text = subprocess.check_output(['tesseract',path,'stdout','-l','por','--psm','7'],
                                       text=True,stderr=subprocess.DEVNULL,timeout=8)
        yield 'Tesseract',text.strip()
    except (OSError,subprocess.SubprocessError):
        pass
    if helper:
        try:
            rows = json.loads(subprocess.check_output([helper,path],stderr=subprocess.DEVNULL,timeout=8))
            yield 'Apple Vision',' '.join(row['text'] for row in rows)
        except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):
            pass


def recover(raw,images,folder,helper):
    model = veiculos.classify(raw)
    if not model:
        return ''
    result = []
    path = Path(folder)/'nome.png'
    for name in list(dict.fromkeys(p.name for p in parties(raw,model[0])))[:4]:
        for reading,image in images:
            if reading.size!=image.size:
                continue
            fragments = locate(reading,name)
            if fragments:
                break
        else:
            continue
        if all(f.confidence is not None and f.confidence>=85 for f in fragments):
            continue
        alternatives = defaultdict(list)
        for percent in (6,8,10,12):
            region = box(fragments,image.size,percent>=10)
            if not region:
                break
            campos_veiculares.enhance(image.crop(region),percent).save(path)
            for engine,text in read(path,helper):
                candidate = name_value(text.strip(' |[].'))
                if (candidate and len(candidate)==len(name) and
                        sum(a!=b for a,b in zip(norm(name),norm(candidate)))==1):
                    alternatives[candidate].append(f'{engine} {percent}%')
        for other,sources in alternatives.items():
            result.append(forms.fold(name+'\n'+other,'Recorte veicular · Nome · '+' / '.join(sources)))
    return ''.join(result)
