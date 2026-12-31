"""Conferência local de chassi em formulários veiculares. Ver docs/Calculos/Guia-VIN.md."""
from pathlib import Path
import re

from PIL import ImageFilter, ImageOps

import campos_veiculares
import forms
import veiculos
from quality import norm

SECTION = 'Conferência de chassi e VIN'
LIMIT = ('Estrutura e ano compatíveis não confirmam a leitura ou a autenticidade. '
         'A posição 9 só é calculada com indicação explícita da regra dos EUA.')
_LABEL = re.compile(r'\b(?:CHASS(?:IS?)?|VIN)\b',re.I)
_TOKEN = re.compile(r'\b[^\W_]{14,21}\b')
_YEARS = 'ABCDEFGHJKLMNPRSTVWXY123456789'
_VALUES = dict(zip('ABCDEFGHJKLMNPRSTUVWXYZ',map(int,'12345678123457923456789')))
_WEIGHTS = (8,7,6,5,4,3,2,10,0,9,8,7,6,5,4,3,2)


def us_digit(code):
    total = sum((int(c) if c.isdigit() else _VALUES[c])*w for c,w in zip(code,_WEIGHTS))
    return '0123456789X'[total%11]


def model_year(text):
    lines = norm(text).splitlines()
    found = set()
    for i,line in enumerate(lines):
        mod = re.search(r'ANO\s*MOD(?:ELO)?\b',line)
        if not mod or 'EXERCICIO' in line:
            continue
        fab = re.search(r'ANO\s*FAB(?:RICACAO)?\b',line)
        for row in lines[i:i+3]:
            if 'EXERCICIO' in row:
                break
            years = re.findall(r'(?<!\w)(?:19|20)\d{2}(?!\w)',row)
            if years:
                if len(years)==(2 if fab else 1):
                    found.add(int(years[int(bool(fab and fab.start()<mod.start()))]))
                break
    if len(found)==1:
        return found.pop()


def candidates(text):
    lines = text.splitlines()
    for i,line in enumerate(lines):
        label = _LABEL.search(line)
        if label:
            for row in [line[label.end():],*lines[i+1:i+3]]:
                if re.search(r'\b(?:MOTOR|OBSERVAÇÕES|RENAVAM|CPF|CNPJ)\b',row,re.I):
                    break
                tokens = [v for v in _TOKEN.findall(row) if re.search('[0-9]',v)]
                if tokens:
                    yield from tokens
                    break


def assess(value,year,us):
    code = value.upper()
    issues = []
    if len(value)!=17:
        issues.append(f'{len(value)} caracteres em vez de 17')
    bad = [str(i) for i,c in enumerate(value,1) if not re.fullmatch('[A-HJ-NPR-Z0-9]',c,re.I|re.ASCII)]
    if bad:
        issues.append('caractere fora do padrão em '+', '.join(bad))
    if issues:
        return False,' · '.join(issues)
    if not code[-4:].isdigit():
        issues.append('final não numérico')
    if code[9] not in _YEARS:
        issues.append('código de ano fora do padrão')
    elif year and 2010<=year<=2039:
        if code[9]!=_YEARS[(year-1980)%30]:
            issues.append(f'posição 10 incompatível com ano-modelo {year}')
    if us and code[8]!=us_digit(code):
        issues.append('DV da posição 9 divergente (EUA)')
    if issues:
        return False,' · '.join(issues)
    note = f'WMI {code[:3]} · VDS {code[3:9]} · VIS {code[9:]}'
    note += f' · ano-modelo {year} compatível' if year and 2010<=year<=2039 else ' · ano-modelo não conferido'
    return True,note+(' · DV compatível (EUA)' if us else ' · posição 9 não verificada')


def context(main):
    return model_year(main),bool(re.search(r'\b49 CFR (?:PART )?565\b',norm(main)))


def check(raw,location):
    main = raw.split('<details>')[0]
    ctx = context(main)
    entries = dict.fromkeys(candidates(main),'principal')
    for title,body in re.findall(r'<details><summary>(.*?)</summary>(.*?)</details>',raw,re.S):
        for value in candidates(body):
            entries.setdefault(value,'recorte' if title.startswith('Recorte veicular') else 'alternativa')
    if not entries and not _LABEL.search(main):
        return [],None
    rows = []
    good = set()
    primary = set()
    uncertain = False
    for value,origin in entries.items():
        ok,detail = assess(value,*ctx)
        if ok:
            good.add(value.upper())
            if origin=='principal':
                primary.add(value.upper())
        elif origin!='principal':
            continue  # A tentativa permanece na auditoria.
        uncertain |= not ok
        status = 'estrutura compatível' if ok else '[CONFERIR]'
        rows.append(f'- {location} · Chassi ({origin}) `{value}` — {status} · {detail}.')
    notice = None
    if len(good)!=1 or uncertain or not primary:
        reason = ('leituras compatíveis distintas' if len(good)>1 else
                  'com leituras divergentes' if primary else
                  'somente em leitura alternativa' if good else 'sem leitura compatível')
        notice = f'- {location} — Chassi {reason}. Conferir no original.'
        rows.append(notice)
    return rows,notice


def report(raw):
    parts = re.split(r'(?m)^## Página (\d+) *$',raw)
    pages = zip(parts[1::2],parts[2::2]) if len(parts)>1 else [('1',raw)]
    rows = [row for page,text in pages if veiculos.classify(text)
            for row in check(text,'Página '+page)[0]]
    return '## '+SECTION+'\n\n'+'\n'.join(rows)+'\n\n> '+LIMIT+'\n\n' if rows else ''


def crops(reading,image):
    labels = [f for line in reading.lines for f in line if _LABEL.search(f.text)]
    if len(labels)!=1 or reading.size!=image.size:
        return
    label = labels[0]
    h = label.h*image.height
    if h<6 or label.h>.09:
        return
    for line in reading.lines:
        hits = [f for f in line if .65*label.h<f.y-label.y<3*label.h
                and abs(f.x-label.x)*image.width<14*h and len(f.text)>=12]
        if len(hits)!=1:
            continue
        x,y = hits[0].x*image.width,hits[0].y*image.height
        gray = image.crop((x-.35*h,y-.81*h,x+22*h,y+.82*h)).convert('L')
        for percent in (6,8):
            yield str(percent)+'%',ImageOps.expand(campos_veiculares.enhance(gray,percent),12,255)
        gray = image.crop((x-.35*h,y-.81*h,x+24*h,y+.90*h)).convert('L')
        blurred = gray.filter(ImageFilter.GaussianBlur(round(.07*h,1)))
        yield 'contraste',ImageOps.expand(ImageOps.autocontrast(blurred,cutoff=(18,22)),16,255)
        return


def recover(raw,images,folder,helper):
    main = raw.split('<details>')[0]
    if not veiculos.classify(raw) or not _LABEL.search(main):
        return ''
    ctx = context(main)
    values = set(candidates(main))
    if len(values)==1 and assess(next(iter(values)),*ctx)[0]:
        return ''
    path = Path(folder)/'chassi.png'
    attempts = {}
    for reading,image in images:
        for variant,pic in crops(reading,image):
            pic.save(path)
            for engine,text in campos_veiculares.read_crop(path,helper,vin=True):
                for token in _TOKEN.findall(text):
                    if re.search('[0-9]',token):
                        attempts.setdefault(token,[]).append(engine+' '+variant)
        if attempts:
            break
    return ''.join(forms.fold('CHASSI: '+token,'Recorte veicular · chassi · '+' / '.join(sources))
                   for token,sources in attempts.items())
