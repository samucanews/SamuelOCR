"""Placas brasileiras em formulários veiculares, por campo e página."""
from collections import defaultdict
from pathlib import Path
import re

from PIL import ImageOps

import campos_veiculares
import cpfcheck
import forms
import veiculos
from evidencia_veicular import Evidence,quality

SECTION = 'Conferência de placas'
LIMIT = 'O formato não confirma a leitura nem a titularidade. Confira as alternativas no original.'
_LABEL = re.compile(r'\bS?PLACA\b(?:[ .:/-]+(?P<ant>ANT(?:ERIOR|IUE|E)?\b)|[ .:-]+ATUAL\b)?',re.I)
_ALT = re.compile(r'<details><summary>(.*?)</summary>(.*?)</details>',re.S)
# O limite à esquerda impede aproveitar um sufixo de motor ou chassi.
_TOKEN = re.compile(r'\b([A-Z0-9]{3})[ -]?([0-9][A-Z0-9][0-9]{2})(?:[ /-]?([A-Z]{2}))?\b',re.ASCII)
_NOISY = re.compile(r'\b(?:[A-Z0-9]{3,5}-[A-Z0-9]{4}|[A-Z0-9]{7})\b',re.ASCII)
_FIELDS = ('atual','anterior')


def display(code):
    return code[:3]+'-'+code[3:] if code[4].isdigit() else code


def scan(text):
    """Procura apenas no rótulo ou na linha de valores imediatamente abaixo."""
    lines = text.upper().splitlines()
    for i,line in enumerate(lines):
        labels = list(_LABEL.finditer(line))
        for j,label in enumerate(labels):
            field = 'anterior' if label['ant'] else 'atual'
            end = labels[j+1].start() if j+1<len(labels) else len(line)
            rows = [line[label.end():end]]
            if len(labels)==1 and i+1<len(lines) and not _LABEL.search(lines[i+1]):
                rows.append(lines[i+1])
            for row in rows:
                row = re.split(r'\b(?:MOTOR|RENAVAM|CHASSIS?|VIN|OBSERVAÇÕES)\b',row)[0]
                hits = list(_TOKEN.finditer(row))
                if hits:
                    for hit in hits:
                        prefix,tail,uf = hit.groups()
                        if prefix.isalpha():
                            yield field,prefix+tail,uf or ''
                        elif any(c.isalpha() for c in prefix):
                            yield field,'',hit[0]
                    break
                noisy = next((m[0] for m in _NOISY.finditer(row)
                              if sum(c.isdigit() for c in m[0])>=2
                              and sum(c.isalpha() for c in m[0])>=2),None)
                if noisy:
                    yield field,'',noisy
                    break


def readings(raw,evidence=None):
    codes = {field:defaultdict(list) for field in _FIELDS}
    issues = defaultdict(list)
    main = raw.split('<details>')[0]
    parts = [('principal',main,'')]
    for n,(title,body) in enumerate(_ALT.findall(raw),1):
        source = 'recorte' if title.startswith('Recorte veicular · placa') else f'alternativa {n}'
        parts.append((source,body,title))
    for source,body,source_title in parts:
        for field,code,uf in scan(body):
            if not code:
                if source=='principal':
                    issues[field].append(uf)
                continue
            if uf and uf not in cpfcheck.STATES:
                if source=='recorte':
                    continue  # Manter a tentativa completa somente na auditoria.
                if source=='principal':
                    issues[field].append('UF '+uf)
                uf = ''
            if source=='recorte' and evidence is not None:
                evidence[field].add((code,uf),source_title)
            if source not in codes[field][code,uf]:
                codes[field][code,uf].append(source)
    return codes,issues


def check(raw,location):
    evidence = {field:Evidence() for field in _FIELDS}
    codes,issues = readings(raw,evidence)
    rows,alerts = [],[]
    common = {c for c,u in codes['atual']} & {c for c,u in codes['anterior']}
    for field,values in codes.items():
        prefix = f'- {location} · Placa {field}'
        distinct = {c for c,u in values}
        states = {u for c,u in values if u}
        best,why = evidence[field].choose(values,{k for k in values if k[0] in common})
        hidden = 0
        for (code,uf),sources in sorted(values.items(),key=lambda pair:pair[0]!=best):
            if best and (code,uf)!=best and 'principal' not in sources and code not in common:
                hidden += 1
                continue
            style = 'antiga' if code[4].isdigit() else 'Mercosul'
            state = ' · UF '+uf if uf else ''
            rows.append(f"{prefix} `{display(code)}` · {style}{state} · {', '.join(sources)}{why if (code,uf)==best else ''}.")
        if hidden:
            rows.append(f'- {location} · Outras leituras de placa {field} na auditoria individual — {hidden}.')
        reasons = []
        if inconclusive(raw,field):
            reasons.append('releitura inconclusiva')
        if issues[field]:
            reasons.append('leitura fora do padrão ('+', '.join(dict.fromkeys(issues[field]))+')')
            if len(distinct)==1:
                reasons.append('há uma placa com formato compatível no mesmo campo')
        if field=='atual' and not values and not reasons and re.search(
                r'(?im)\bPLACA(?![ .:/-]+ANT)\b[ :.-]*(?:\n[ \t]*)?(?:\?+|ILEG[IÍ]VEL)',raw.split('<details>')[0]):
            reasons.append('sem leitura confiável')
        if len(distinct)>1:
            positions = [str(i+1) for i,chars in enumerate(zip(*distinct)) if len(set(chars))>1]
            reasons.append('leituras divergentes nas posições '+', '.join(positions))
        if len(states)>1:
            reasons.append('UF divergente')
        if values and not any('principal' in sources for sources in values.values()):
            reasons.append('somente em leitura alternativa')
        if reasons:
            alerts.append(prefix+' — '+' · '.join(reasons)+'. Confira no original.')
    for code in sorted(common):
        rows.insert(0,f'- {location} · [COINCIDENTE] `{display(code)}` aparece nos campos atual e anterior.')
    return rows,alerts


def report(raw):
    parts = re.split(r'(?m)^## Página (\d+) *$',raw)
    pages = zip(parts[1::2],parts[2::2]) if len(parts)>1 else [('1',raw)]
    rows = []
    for page,body in pages:
        if veiculos.classify(body):
            entries,alerts = check(body,'Página '+page)
            rows.extend(entries)
            rows.extend('- [CONFERIR] '+a[2:] for a in alerts)
    return '## '+SECTION+'\n\n'+'\n'.join(rows)+'\n\n> '+LIMIT+'\n\n' if rows else ''


def inconclusive(raw,field):
    return 'Recorte veicular · placa '+field+' · inconclusivo' in raw


def locate(reading,image,field):
    if not reading or not image or reading.size!=image.size:
        return
    candidates = []
    for line in reading.lines:
        for label in line:
            match = _LABEL.search(label.text)
            if not match or bool(match['ant'])!=(field=='anterior'):
                continue
            # Fragmentos do Tesseract podem separar PLACA e ANT.
            if not match['ant'] and re.search(r'\bPLACA +ANT',reading.line_text(line),re.I):
                continue
            for below in reading.lines:
                hits = [f for f in below if .6*label.h<f.y-label.y<3*label.h
                        and abs(f.x-label.x)*image.width<6*label.h*image.height
                        and 6<=len(f.text.strip())<=12 and re.search('[0-9]',f.text)]
                candidates.extend(f for f in hits if 6<=f.h*image.height<=.09*image.height)
                if len(candidates)>1:
                    return
    if candidates:
        return candidates[0]


def crops(reading,image,field):
    f = locate(reading,image,field)
    if not f:
        return
    x,y,h = f.x*image.width,f.y*image.height,f.h*image.height
    # Deixar espaço para o último dígito e a UF sem avançar na linha abaixo.
    span = 8.5 if field=='anterior' else 7.2
    pic = image.crop((max(0,x-.3*h),max(0,y-.75*h),
                      min(image.width,x+span*h),min(image.height,y+.75*h)))
    suffix = quality(pic)
    yield 'original'+suffix,pic
    gray = ImageOps.autocontrast(pic.convert('L'),cutoff=2)
    yield 'contraste'+suffix,gray.resize((gray.width*2,gray.height*2))


def weak_field(images,field,code):
    for reading,image in images:
        f = locate(reading,image,field)
        if not f:
            continue
        token = _TOKEN.fullmatch(f.text.strip().upper())
        if token and token[1]+token[2]==code:
            if f.confidence is not None and f.confidence < 65:
                return True
        elif _NOISY.fullmatch(f.text.strip().upper()):
            return True
    return False


def recover(raw,images,folder,helper):
    if not veiculos.classify(raw):
        return ''
    codes,issues = readings(raw)
    main = raw.split('<details>')[0]
    # Conferir cada campo separadamente. Não usar a placa anterior para preencher a atual.
    nearby = any(sum(x!=y for x,y in zip(a,b))==1 for a,_ in codes['atual']
                 for b,_ in codes['anterior'])
    path = Path(folder)/'placa.png'
    out = []
    for field,values in codes.items():
        if not nearby and len(values)==1:
            sources = next(iter(values.values()))
            if 'principal' in sources:
                if len(sources)>1:
                    continue
                if not issues[field] and not weak_field(images,field,next(iter(values))[0]):
                    continue
        if not values and not issues[field] and (field=='anterior' or not any(
                not label['ant'] for label in _LABEL.finditer(main))):
            continue
        attempts = defaultdict(list)
        calls = 0
        for reading,image in images:
            for variant,pic in crops(reading,image,field):
                pic.save(path)
                calls += 1
                confirmed = False
                for engine,text in campos_veiculares.read_crop(path,helper,vin=True,single=True):
                    token = text.strip().upper()
                    match = _TOKEN.fullmatch(token)
                    if match and match[1].isalpha() and (not match[3] or match[3] in cpfcheck.STATES):
                        attempts[token].append(engine+' '+variant)
                        confirmed = len(values)==1 and (match[1]+match[2],match[3] or '') in values
                if calls>=2 or confirmed:
                    break
            if calls:
                break
        if not attempts and (values or calls):
            out.append(forms.fold('Conferir a placa no original.',
                       'Recorte veicular · placa '+field+' · inconclusivo'))
        for token,sources in attempts.items():
            out.append(forms.fold('PLACA '+field.upper()+': '+token,
                       'Recorte veicular · placa '+field+' · '+' / '.join(sources)))
    return ''.join(out)
