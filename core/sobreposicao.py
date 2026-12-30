"""Trechos de rolagem coincidentes. Não eliminar nem fundir eventos."""
import re
from datetime import date
from difflib import SequenceMatcher
from itertools import combinations

MONTHS='janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
LOG=re.compile(r'^\| (\d+) \| `([a-z0-9.-]+)` \| (—|\d\d:\d\d:\d\d) \|',re.M)


def days(text):
    result=set()
    for d,m,y in re.findall(r'\b(\d{1,2})(?: de |/)([a-zç]+|\d{1,2})(?: de |/)(\d{4})\b',text.lower()):
        try:
            result.add(date(int(y),int(m) if m.isdigit() else MONTHS.index(m)+1,int(d)))
        except ValueError:
            pass
    return result


def collect(origin,body,summary,screen):
    main=re.sub(r'<details\b[^>]*>.*?</details>','',body,flags=re.S|re.I)
    rows=LOG.findall(summary)
    if rows:
        yield origin,'log',days(main),rows
    elif '## Tabelas reconstruídas' in summary:
        for n,section in re.findall(r'^#### Tabela (\d+)\n\n(.*?)(?:\n\n|\Z)',summary,re.M|re.S):
            data=section.splitlines()[2:]
            yield origin+f' · tabela {n}','tabela',set(),[
                (str(i),line.strip(),'') for i,line in enumerate(data,1)]
    elif screen:
        yield origin,'texto',set(),[(str(i),' '.join(line.split()),'')
            for i,line in enumerate(main.strip().splitlines(),1) if line.strip()]


def match(left,right,kind):
    # Testar a cauda contra o início, com até duas grafias afetadas por OCR.
    # Pelo menos uma das três primeiras chaves precisa coincidir exatamente.
    if len(left)<3 or len(right)<3:
        return
    starts={i-j for j,(_,key,_) in enumerate(right[:3])
            for i,(_,candidate,_) in enumerate(left) if candidate==key and i>=j}
    for start in sorted(starts):
        count=len(left)-start
        if not 3<=count<=len(right):
            continue
        pairs=list(zip(left[start:],right[:count]))
        if len({a[1] for a,b in pairs})<3 or len({b[1] for a,b in pairs})<3:
            continue
        if kind!='log':
            if all(a[1]==b[1] for a,b in pairs) and sum(len(a[1]) for a,b in pairs)>=24:
                return pairs
            continue
        different=[(a,b) for a,b in pairs if a[1]!=b[1]]
        if len(different)>min(2,count-3):
            continue
        if any(a[2]!=b[2] and '—' not in (a[2],b[2]) for a,b in pairs):
            continue
        if sum(a[2]==b[2]!='—' for a,b in pairs)<2:
            continue
        if all(a[1].split('.')[-1]==b[1].split('.')[-1] and
               SequenceMatcher(None,a[1],b[1]).ratio()>=.9 for a,b in different):
            return pairs


def report(items,links=None):
    result=[]
    for a,b in combinations(items,2):
        if a[0].split(' · tabela ')[0]==b[0].split(' · tabela ')[0]:
            continue
        if a[1]!=b[1] or (a[2] and b[2] and a[2].isdisjoint(b[2])):
            continue
        options=[]
        for first,last in ((a,b),(b,a)):
            left,right=first[3],last[3]
            pairs=match(left,right,a[1])
            if not pairs and a[1]=='tabela' and left and right and left[0][1]==right[0][1]:
                pairs=match(left,right[1:],a[1])
            if pairs:
                options.append((first,last,pairs))
        if not options:
            continue
        first,last,pairs=max(options,key=lambda item:len(item[2]))
        if links is not None and first[1]=='log':
            links.extend(((first[0],x[0]),(last[0],y[0])) for x,y in pairs)
        where=[f'{item[0]} · linhas {pairs[0][k][0]}–{pairs[-1][k][0]}' for k,item in enumerate((first,last))]
        issues=[a[0]+'/'+b[0] for a,b in pairs if a[1:]!=b[1:] or a[2]=='—']
        note=' [CONFERIR] Grafia ou horário incerto nos pares '+', '.join(issues)+'.' if issues else ''
        result.append(f'- {len(pairs)} linhas com possível sobreposição — '+ ' e '.join(where)+'.'+note)
    if result:
        result.append('- Todas as linhas foram preservadas. Confira as fontes antes de contar eventos únicos.')
    return result
