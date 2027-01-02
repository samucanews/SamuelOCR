"""Apresentação de leituras de matrícula. Não altera o texto de auditoria."""
from collections import Counter, defaultdict
from decimal import Decimal
import re
import unicodedata

import matricula as reg


def key(text):
    return ''.join(c for c in unicodedata.normalize('NFD',text.lower())
                   if not unicodedata.combining(c))


def tokens(text):
    return Counter(re.findall(r'\w+',key(text)))


def overlap(a,b):
    return sum((a & b).values())/max(1,sum(a.values()),sum(b.values()))


def defects(text):
    return len(re.findall(r'[~<>@#$%{}\\|_�]|\dm[½7?]|\d,\s+\d|\bIM VEL\b',text))


def condense(page):
    """Excluir só repetição extensa. Destacar números ausentes da versão escolhida."""
    if page.count('### Leitura da imagem')!=1:
        return page,''
    native,image=page.split('### Leitura da imagem')
    if min(len(native),len(image))<400 or overlap(tokens(native),tokens(image))<.80:
        return page,''
    selected,other,label=native,image,'texto embutido'
    if page_score(image)>page_score(native):
        selected,other,label=image,native,'OCR da imagem'
    # Sinalizar divergências sem recolocar blocos repetidos na apresentação.
    numbers=r'\d+(?:[.,/-]\d+)*'
    known=set(re.findall(numbers,selected))
    differences=[line.strip() for line in other.splitlines()
                 if set(re.findall(numbers,line))-known]
    if differences:
        label+=f' ({len(differences)} linhas da outra leitura com números distintos, confira a auditoria)'
    return '\n\n'+selected.strip()+'\n\n',label


DESCRIPTION=re.compile(r'(?im)^im[óo]vel:[ \t]*apartamento\b[^\n]*(?:\n(?!\n)[^\n]*){0,7}')
MEASURES=re.compile(r'\b\d+(?:\.\d{3})*,[ \t]*\d+(?=\s*%?m)',re.I)


def description(text):
    match=DESCRIPTION.search(text)
    if not match:
        return ''
    block,sep,_=match[0].partition('com direito')
    return block if sep and len(block)<650 else ''


def recover(main,raw):
    """Trocar um bloco inteiro somente com remissão, unidade e medidas concordantes."""
    if not re.search(r'(?i)apartamento\s+\d+,\s+com [áa]rea',main):
        return main,''
    number=reg.number(main)
    address=reg.confirmed_address(main,number) if number else []
    if len(address)<2 or not address[1].startswith('Apto '):
        return main,''
    damaged=description(main)
    values=MEASURES.findall(damaged)
    if len(values)<2 or main.count(damaged)!=1:
        return main,''
    def digits(block):
        return Counter(re.findall(r'\d+',re.sub(r'(?i)(?<=\d)m2\b','m²',block)))
    page=re.findall(r'(?m)^## Página (\d+)',main[:main.index(damaged)])
    if not page:
        return main,''
    chunks=re.split(r'(?m)^## Página (\d+)[ \t]*$',raw)
    source=dict(zip(chunks[1::2],chunks[2::2])).get(page[-1],'')
    for label,alt in re.findall(r'<details><summary>([^<]+)</summary>(.*?)</details>',source,re.S):
        block=description(alt)
        if not block or digits(block)!=digits(damaged):
            continue
        if [reg.compact(x) for x in MEASURES.findall(block)]!=[reg.compact(x) for x in values]:
            continue
        flat=' '.join(block.split())
        street,door=address[0].rsplit(', ',1)
        if (street,door) not in reg.AFTER.findall(flat) or not re.match(
                r'(?i)im[óo]vel: apartamento '+re.escape(address[1][5:])+r'\b',flat):
            continue
        if not any(reg.compact(m[1])==number for m in reg.HEADER.finditer(alt)):
            continue
        block=re.sub(r'(?<=\d)%(?=m\?)','',block)
        engine=next((e for e in ('Tesseract','Vision') if e in label),'OCR alternativo')
        return main.replace(damaged,block,1),f'Página {page[-1]} — descrição reorganizada com {engine}. Confira porta, unidade e áreas na imagem.'
    return main,''


# Comparar somente rótulos equivalentes na mesma página, sem somar unidades.
AREA_LABELS={
    'lote':r'(?:area (?:do lote|do terreno)|terreno,? lote \d+[^.;]{0,12}[. ]+do quarteirao \d+[^.;]{0,85}?com [ae]rea)',
    'construída':r'[ae]rea construida',
    'privativa principal':r'area privativa principal',
    'privativa acessória':r'area privativa acessoria',
    'privativa total':r'area (?:privativa total|total privativa)',
    'comum':r'area (?:de uso )?comum',
    'real total':r'area real total',
}
SQUARE=re.compile(r'[mM](?:²|2|\^2)\b')
AREA_PATTERNS={field:re.compile(r'\b'+pattern+r'\b(?: de)?[ :•=\-]*'
                    r'(\d{1,3}(?:\.\d{3})+|\d{1,8})(,\d{1,6})? *m(?:²|2|\^2)\b')
               for field,pattern in AREA_LABELS.items()}
ALT=re.compile(r'<details><summary>([^<]+)</summary>(.*?)</details>',re.S|re.I)


def area_alerts(raw):
    chunks=re.split(r'(?m)^## Página (\d+)[ \t]*$',raw)
    pages=zip(chunks[1::2],chunks[2::2]) if len(chunks)>1 else [('1',raw)]
    notes=[]
    for page,body in pages:
        if '<details>' not in body or not SQUARE.search(body):
            continue
        sources=[('principal',ALT.sub('',body))]
        for label,text in ALT.findall(body):
            engine=next((e for e in ('Tesseract','Vision') if e in label),None)
            if engine and 'principal' not in label.lower():
                sources.append((engine,text))
        observed=defaultdict(dict)
        for source,text in sources:
            # Limitar o trabalho aos rótulos próximos de unidades de área.
            ends=[m.end() for m in SQUARE.finditer(text)]
            if not ends:
                continue
            flattened='; '.join(' '.join(key(text[max(0,end-200):end]).split()) for end in ends)
            for field,pattern in AREA_PATTERNS.items():
                values={}
                for whole,frac in pattern.findall(flattened):
                    value=Decimal(whole.replace('.','')+(frac.replace(',','.') or ''))
                    values[value]=whole+frac
                if len(values)==1:
                    value,shown=next(iter(values.items()))
                    observed[field].setdefault(value,(source,shown))
        for field,values in observed.items():
            if len(values)>1 and len({src for src,_ in values.values()})>1:
                readings=' / '.join(f'{src} {shown} m²' for src,shown in values.values())
                notes.append(f'Página {page} — Divergência de área ({field}) — {readings}. Confira no original antes de usar a medida.')
    return notes


def presentation(main,raw):
    if not reg.is_sheet(main):
        return ''
    text,note=recover(main,raw)
    notes=area_alerts(raw)
    if note:
        notes.append(note)
    if '### Leitura da imagem' in text:
        chunks=re.split(r'(?m)^(## Página \d+)[ \t]*$',text)
        for j in range(2,len(chunks),2):
            chunks[j],label=condense(chunks[j])
            if label:
                notes.append(chunks[j-1][3:]+' — repetição abreviada. Fonte principal: '+label+'.')
        text=''.join(chunks)
    reading=reg.reading(text)
    if notes:
        if not reading:
            reading=reg.READING+'\n\n'+re.sub(r'(?m)^## Página ', '#### Página ',text)+'\n\n'
        info='\n'.join('> '+line for line in notes)
        reading=reading.replace(reg.READING,reg.READING+'\n\n'+info+
            '\n> As leituras completas permanecem na transcrição bruta individual.',1)
    return reading


def comparison_entry(content):
    """Exigir número e descrição, sem usar o nome do arquivo como evidência."""
    head,sep,raw=content.partition('## Transcrição bruta (auditoria)')
    if not sep or reg.READING not in head or '## Item ZIP ' in content:
        return None
    if 'Cabeçalhos divergentes' in head or 'números de matrícula diferentes' in head:
        return None
    raw=raw.partition('## Resumo auxiliar')[0]
    main=re.sub(r'<details\b[^>]*>.*?</details>','',raw,flags=re.S|re.I)
    number=reg.number(main)
    if not number:
        return None
    parts=reg.confirmed_address(reg.corroborate(main,raw),number)
    if len(parts)<2 or not parts[1].startswith(('Apto ','Casa ','Quadra ','Sala ','Loja ','Unidade ')):
        return None
    pages=re.split(r'(?m)^#### Página (\d+)[ \t]*$',head.split(reg.READING,1)[1])
    if len(pages)<3:
        return None
    identity=(number.replace('.',''),key(parts[0]),key(parts[1]))
    codes={re.sub(r'\D','',m[0]) for m in reg.cnm.CODE.finditer(main)}
    return identity,reg.office(main),dict(zip(pages[1::2],pages[2::2])),codes


def page_score(text):
    measures=len(set(re.findall(r'\d+,\s*\d+\s*m[²2]\b',text)))
    return (len(set(re.findall(r'\b[^\W\d_]{4,}\b',text.lower())))
            -2*defects(text)-40*text.count('### Leitura da imagem')
            +12*measures)


def compare(entries,linked):
    groups=defaultdict(list)
    for i,(identity,office,pages,codes) in entries.items():
        groups[identity].append((i,office,pages,codes))
    lines=[]
    for group in groups.values():
        if len(group)<2 or len({office for _,office,_,_ in group if office})>1:
            continue
        if len(set().union(*(codes for _,_,_,codes in group)))>1:
            continue
        candidates=defaultdict(list)
        for i,_,pages,_ in group:
            for page,body in pages.items():
                candidates[page].append((i,body))
        # Não presumir que páginas de mesmo número têm o mesmo conteúdo.
        choices=[]
        for page,rows in candidates.items():
            if len(rows)!=len(group):
                continue
            base=tokens(rows[0][1])
            if len(base)<35 or any(overlap(base,tokens(text))<.52 for _,text in rows[1:]):
                continue
            best=max(rows,key=lambda row:page_score(row[1]))
            readings={tuple(re.findall(r'\d+,\s*\d+\s*m²',body)) for _,body in rows}
            choices.append((page,best,len(readings)>1))
        if not choices:
            continue
        linked.update(i for i,_,_,_ in group)
        labels=', '.join(f'{i:02d}' for i,_,_,_ in group)
        lines.append(f'- Arquivos {labels} — possível versão do mesmo registro. Compare as datas e os atos. A sugestão considera legibilidade, sem confirmar vigência ou exatidão.')
        for page,(i,body),different in choices:
            note=' Confira as áreas nas duas leituras.' if different else ''
            lines.append(f'  - Página {page} — consultar arquivo {i:02d}.{note}')
            snippet=description(body)
            if snippet:
                lines.append('    - Trecho sugerido — '+' '.join(snippet.split()).rstrip(' ,')+' […]')
    return lines


def iptu_rows(text):
    """Recuperar somente os campos imediatamente ligados a Dados do Imóvel."""
    if not re.search(r'(?i)\bIPTU\b',text) or text.count('## Página ')>1:
        return []
    match=re.search(r'(?im)^[ \t]*dados do im[óo]vel[ \t]*:?[ \t]*\r?\n[ \t]*'
                    r'inscri[çc][ãa]o:[ \t]*([0-9][0-9.-]{3,31})(?=[ \t]*(?:n[º°o.]|data de cadastro|$))',text)
    if not match or len(re.findall(r'(?im)^\s*inscri[çc][ãa]o:',text))!=1:
        return []
    rows=['Inscrição imobiliária: '+match[1]]
    years=set(re.findall(r'(?i)\bexerc[íi]cio(?: de|:)?[ \t]+((?:19|20)\d\d)\b',text))
    if len(years)==1:
        rows.append('Exercício: '+years.pop())
    section=text[match.end():match.end()+420]
    found=re.findall(rf'(?im)\bendere[çc]o[ \t]+({reg.STREET}),[ \t]*(\d{{1,6}})\b'
                     r'[^\n]{0,80}\n[ \t]*do im[óo]vel\b',section)
    if len(found)==1 and not re.search(r'(?i)\b(?:cpf|cnpj|cep|contribuinte|correspondência)\b',found[0][0]):
        street,num=found[0]
        rows.append(f'Endereço do imóvel: {street}, {num}')
    return rows
