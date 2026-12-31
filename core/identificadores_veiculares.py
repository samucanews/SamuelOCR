"""Leitura local de campos auxiliares. Nunca publicar códigos de segurança no resumo."""
from collections import defaultdict
from pathlib import Path
import re

from PIL import Image, ImageFilter, ImageOps

import numpy as np
import forms
import veiculos
from evidencia_veicular import Evidence,quality

SECTION = 'Identificadores auxiliares do veículo'
LIMIT = ('Conferência de leitura, sem validação de dígitos ou autenticidade. '
         'Consulte códigos de segurança na transcrição individual.')
CRV = 'Número do CRV'
MOTOR = 'Motor'
SEC = 'Código de segurança do '
_CRV = re.compile(r'\bN(?:[ÚU]M(?:ERO)?\.?|[. ]*[º°O])\s*(?:DO\s+)?CRV\b',re.I)
_MOTOR = re.compile(r'\bMOTOR\b',re.I)
_SERIAL = re.compile(r'\bN[. ]*[º°O]\s*[:.-]?\s*([0-9]{12})\b',re.I)
_ALT = re.compile(r'<details><summary>(.*?)</summary>(.*?)</details>',re.S)
_ENGINE = re.compile(r'(?<![\w./-])[A-Z0-9]+(?:[*-][A-Z0-9]+)*\*?(?![\w./-])',re.ASCII)
_CROP = 'Recorte veicular · identificador · '


def security(kind):
    return SEC+('CRLV-e' if kind.upper().replace('-','').replace(' ','')=='CRLVE' else kind.upper())


def engines(value):
    for match in _ENGINE.finditer(value.upper()):
        token = match[0]
        flat = token.replace('*','').replace('-','')
        if 6<=len(flat)<=16 and sum(c.isdigit() for c in flat)>=3:
            yield token


def scan(text,paper=False):
    """Usa colunas conhecidas e interrompe a busca ao mudar de campo."""
    lines = text.splitlines()
    if paper:
        for line in lines[:12]:
            if 'CERTIFICADO DE REGISTRO' in line.upper():
                break
            serial = _SERIAL.search(line)
            if serial and ('DETRAN' in line.upper() or not line[:serial.start()].strip()):
                yield CRV,serial[1]
    for match in veiculos.security_codes(text):
        yield security(match['kind']),match['code']
    for i,line in enumerate(lines):
        label = _CRV.search(line)
        if label:
            for row in [line[label.end():],*lines[i+1:i+3]]:
                row = row.strip(' :.|=-\t')
                # O texto vertical do QR pode ficar entre o rótulo e o valor.
                if row.upper() in ('','NOME') or re.fullmatch('[a-z][A-Za-z]{2,7}',row):
                    continue
                hit = re.match(r'([0-9]{12}\b|\*{3,})',row)
                if hit:
                    yield CRV,hit[1]
                break
        label = _MOTOR.search(line)
        if not label:
            continue
        tail = line[label.end():].strip(' :|=.-\t')
        if not tail or re.match(r'CMT\b',tail,re.I):
            if i+1>=len(lines):
                continue
            tail = lines[i+1].strip()
            if re.search(r'\b(?:CPF|CNPJ|CHASSIS?|RENAVAM|CRV|PLACA|DATA|SEGURANÇA)\b',tail,re.I):
                continue
            if re.search(r'\bPLACA\b',line[:label.start()],re.I):
                tail = re.sub(r'^[A-Z]{3}-?\d[A-Z0-9]\d\d\s+\d{4}\s+','',tail,flags=re.I)
        tail = re.sub(r'^QRCODE\s+','',tail,flags=re.I)
        value = next(engines(tail.rstrip('-~')),None)
        if value and tail.upper().startswith(value):
            yield MOTOR,value


def numeric_engines(text):
    if not _MOTOR.search(text) or not veiculos.classify(text):
        return set()
    return {value for field,value in scan(text) if field==MOTOR and value.isdigit()}


def labels(main):
    found = {security(m['kind']) for m in veiculos.SECURITY_LABEL.finditer(main)}
    if _CRV.search(main):
        found.add(CRV)
    if _MOTOR.search(main):
        found.add(MOTOR)
    return found


def check(raw,location):
    main = forms.plain(raw)
    paper = veiculos.classify(main)
    fields = labels(main)
    data = defaultdict(lambda:defaultdict(list))
    evidence = defaultdict(Evidence)
    parts = [('principal',main,'')]
    for i,(title,body) in enumerate(_ALT.findall(raw),1):
        crop = title.startswith(_CROP)
        parts.append(('recorte' if crop else f'alternativa {i}',body,title))
    for source,body,title in parts:
        for field,value in scan(body,bool(paper and paper[0]==veiculos.CRV)):
            if source!='principal' and field not in fields and source!='recorte':
                continue
            if source=='recorte':
                evidence[field].add(value,title)
            if source not in data[field][value]:
                data[field][value].append(source)
    rows,alerts = [],[]
    # Confrontar potência apenas com unidade explícita, sem inferir pelo modelo.
    cv = re.compile(r'(?<![\d.,])([0-9]{2,4})[ ]*CV\b',re.I)
    original = cv.findall(main)
    if len(original)==1:
        alternatives = sorted({n for _,body in _ALT.findall(raw) for n in cv.findall(body)
                               if int(n)!=int(original[0])})
        if alternatives:
            alerts.append(f'- {location} · Potência — {original[0]} CV na leitura principal e '+
                          ' / '.join(alternatives)+' CV em alternativas. Confira no original.')
    for field in sorted(fields|data.keys()):
        options = data[field]
        prefix = f'- {location} · {field}'
        best,why = evidence[field].choose(options)
        partial = field==MOTOR and any(len(v)<9 and 'principal' in src for v,src in options.items())
        if partial:
            best,why = None,''
        hidden = 0
        for value,sources in sorted(options.items(),key=lambda pair:pair[0]!=best):
            if ((best and best!=value) or partial) and 'principal' not in sources:
                hidden += 1
                continue
            if field.startswith(SEC):
                note = '11 dígitos · valor reservado à auditoria'
                if len(options)>1:
                    note += f' · {len(options)} leituras distintas'
            elif value.startswith('*'):
                note = 'mascarado no documento'
            else:
                note = '`'+value+'`'
            if best==value and field.startswith(SEC):
                note += ' · ver '+', '.join(sorted({t for _,t in evidence[field].votes[value]}))
            entry = prefix+' — '+note+' · '+', '.join(sources)+(why if best==value else '')+'.'
            if entry not in rows:
                rows.append(entry)
        if hidden:
            rows.append(f'- {location} · Outras leituras de {field[:1].lower()+field[1:]} na auditoria individual — {hidden}.')
        reason = None
        if not options:
            reason = 'sem leitura segura'
        elif partial:
            reason = 'leitura possivelmente parcial'
        elif len(options)>1:
            reason = 'leituras divergentes'
        elif not any('principal' in s for s in options.values()):
            reason = 'somente em leitura alternativa'
        if reason:
            alerts.append(prefix+' — '+reason+'. Confira no original.')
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


def regions(reading,image,paper):
    if reading.size!=image.size:
        return
    for i,line in enumerate(reading.lines):
        for f in line:
            x,y,h = f.x*image.width,f.y*image.height,f.h*image.height
            if not 7<=h<=.09*image.height:
                continue
            def crop(left,top,right,bottom):
                return image.crop((x+left*h,y+top*h,x+right*h,y+bottom*h))
            # Linhas sobrepostas no canto superior de um CRV em papel.
            if (paper and i<6 and f.x>.45 and f.y<.30 and re.match(r'N[º°O]',f.text,re.I)
                    and sum(c.isdigit() for c in f.text)>=9 and
                    any(g is not f and g.x>f.x and 0<g.y-f.y<f.h and g.text.isdigit()
                        and len(g.text)>=5 for g in line)):
                yield CRV,crop(.55,-.58,6.1,.02),h,False
                yield SEC+'CRV',crop(.53,-.12,5.9,.6),h,'sobreposto'
            security_label = veiculos.SECURITY_LABEL.search(f.text)
            field = (security(security_label['kind']) if security_label else
                     CRV if _CRV.search(f.text) else MOTOR if _MOTOR.search(f.text) else None)
            if not field:
                continue
            if field==MOTOR and any(c.isdigit() for c in f.text):
                yield field,crop(-.25,-.72,14,.72),h,True
                continue
            for below in reading.lines[i+1:i+3]:
                hits = [g for g in below if .6*f.h<g.y-f.y<3*f.h and
                        abs(g.x-f.x)*image.width<5*h and len(g.text)>=5
                        and any(c.isdigit() for c in g.text)]
                if len(hits)==1:
                    g = hits[0]
                    x,y,h = g.x*image.width,g.y*image.height,g.h*image.height
                    if 7<=h<=.09*image.height:
                        yield field,crop(-.25,-.72,14 if field==MOTOR else 10,.72),h,False
                    break


def treatments(field,pic,h,layout):
    from campos_veiculares import enhance
    gray = pic.convert('L')
    if field==MOTOR:
        for k in (6,8):
            yield f'{k}%',enhance(gray,k)
        # Atenuar tinta colorida em carimbos e assinaturas. O traço
        # original permanece disponível mesmo se o filtro apagar detalhes.
        rgb = np.asarray(pic.convert('RGB'),dtype=float)
        high = rgb.max(axis=2)
        clean = Image.fromarray(np.clip(high+1.5*(high-rgb.min(axis=2)),0,255).astype('uint8'))
        for name,layer in [('tinta',clean),('canal azul',pic.convert('RGB').getchannel('B'))]:
            yield name,ImageOps.autocontrast(layer.filter(ImageFilter.GaussianBlur(.025*h)),cutoff=(13,18))
        # Limitar o efeito de rubricas e bordas na parte inferior da linha.
        if layout is True:
            strip = gray.crop((round(.15*h),round(.22*h),gray.width-round(.4*h),gray.height-round(.26*h)))
            yield 'faixa central',ImageOps.autocontrast(strip,cutoff=(4,7))
        return
    for label,layer in [('',gray),('linha inferior ',gray.crop((0,round(.06*h),gray.width,gray.height)))]:
        if label and layout!='sobreposto':
            continue
        yield label+'cinza',layer
        yield label+'contraste',ImageOps.autocontrast(layer.filter(ImageFilter.GaussianBlur(.035*h)),cutoff=(15,18))


def recover(raw,images,folder,helper):
    from campos_veiculares import read_crop
    model = veiculos.classify(raw)
    if not model:
        return ''
    paper = model[0]==veiculos.CRV
    main = forms.plain(raw)
    known = dict(scan(main,paper))
    needed = labels(main)-known.keys()
    if paper:
        needed.update({CRV,SEC+'CRV'}-known.keys())
    if _MOTOR.search(main) and (paper or model[0]==veiculos.PARTIAL or len(known.get(MOTOR,''))<9):
        needed.add(MOTOR)
    if not needed:
        return ''
    path = Path(folder)/'auxiliar.png'
    attempts = defaultdict(list)
    for reading,image in images:
        for field,gray,h,inline in regions(reading,image,paper):
            if field not in needed:
                continue
            needed.remove(field)
            for variant,pic in treatments(field,gray,h,inline):
                variant += quality(gray)
                ImageOps.expand(pic,12,255).save(path)
                for engine,text in read_crop(path,helper,vin=field==MOTOR):
                    value = text.strip()
                    if field==MOTOR:
                        if inline:
                            value = next((v for k,v in scan(value) if k==MOTOR),None)
                        else:
                            value = next(engines(value),None)
                        if not value:
                            continue
                    elif not re.fullmatch('[0-9]{12}' if field==CRV else '[0-9]{11}',value):
                        continue
                    attempts[field,value].append(engine+' '+variant)
    return ''.join(forms.fold(field+': '+value,_CROP+field+' · '+' / '.join(sources))
                   for (field,value),sources in attempts.items())
