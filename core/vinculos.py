"""Vínculos expressos em certidões, separados por página e assento."""
import re
from collections import defaultdict
from quality import norm
import cpfcheck
import registro_civil as civil

NAME = r"[A-Za-zÀ-ÿ'’-]+(?: +[A-Za-zÀ-ÿ'’-]+){1,10}"
PAIR = re.compile(r'(?im)^(?:nomes? dos cônjuges|cônjuges|nubentes|casamento de)[ :–—]*\s*('+NAME+r')(?:\s+(?:com|e)\s+|[ ]*[/|][ ]*|\n)('+NAME+r') *$')


CPF = r'\d{3}[. ]?\d{3}[. ]?\d{3}[- ]?\d{2}'
TITLE = r'(?i)\bcertid[aã]o de casamento\b'


def header_people(text):
    match = re.search(TITLE, text)
    if not match:
        return []
    lines = [line.strip(' “”:|/') for line in text[match.end():].strip().splitlines()[:8]]
    if not lines or not re.fullmatch(r'NOMES?(?: CPF| ATUAL DOS CÔNJUGES: NÚMERO DO CPF)?',lines[0],re.I):
        return []
    people = []
    for line in lines[1:]:
        if not line or line.upper()=='CPF':
            continue
        if re.fullmatch(CPF,line) and people and not people[-1][1]:
            people[-1][1] = line
            continue
        if len(people)==2:
            break
        m = re.fullmatch('('+NAME+r')(?:(?: *- *)? *CPF:?)?(?: +('+CPF+'))?',line,re.I)
        if not m:
            return []
        people.append([re.sub(r' +CPF$','',m[1],flags=re.I).rstrip(' -'),m[2]])
    return people if len(people)==2 else []


def identity(summary, ref, identities):
    if '## CNH — resumo para conferência' in summary:
        kind = 'CNH'
    elif re.search(r'(?im)^## (?:RG|CIN|Carteira de identidade) —',summary):
        kind = 'Identidade'
    else:
        return
    names = re.findall(r'(?m)^- \*\*Nome\*\* (.+)$',summary)
    nums = re.findall(r'(?m)^- \*\*CPF\*\* ('+CPF+r') *$',summary)
    if len(names)==len(nums)==1:
        num = re.sub(r'\D','',nums[0])
        if cpfcheck.valid(num):
            identities.setdefault(num,[]).append((names[0],kind,ref))


def collect(body, ref, groups, alerts):
    text = re.sub(r'<details\b[^>]*>.*?</details>', '', body, flags=re.S|re.I)
    header = re.findall(r'(?i)\bcertid[aã]o de casamento\b', text)
    if not header and not re.search(r'(?i)\bassento de casamento\b', text):
        return False
    fields = defaultdict(list)
    for row in civil.marriage(text):
        label, value = row[2:].split(' — ', 1)
        fields[label].append(value)
    ids = set(civil.extract(text))
    books = civil.printed(text)
    people = header_people(text)
    if len(header)>1 and len(ids)==1:
        parts = re.split(r'(?i)(?=\bcertid[aã]o de casamento\b)',text)[1:]
        matched = [part for part in parts if set(civil.extract(part))==ids]
        if len(matched)==1 and all(not header_people(part) for part in parts if part not in matched):
            alerts.append(f'- {ref} — trecho incompleto desconsiderado. Conferir a via com matrícula legível.')
            return collect(matched[0],ref,groups,alerts)
        people_sets = [header_people(part) for part in parts]
        if all(people_sets) and len({tuple((norm(n),re.sub(r'\D','',raw or '')) for n,raw in pair) for pair in people_sets})==1 and all(set(civil.extract(part))==ids for part in parts):
            header = header[:1]
        else:
            alerts.append(f'- {ref} — conferir trechos repetidos ou incompletos da certidão.')
            return False
    if len(header)>1 or len(ids)>1 or len(books)>1:
        alerts.append(f'- {ref} — possíveis assentos distintos. Conferir cônjuges.')
        return False
    pairs = [[n for n,_ in people]] if people else list(PAIR.findall(text))
    if len(pairs)==1 and re.match(r'(?i)^(com|e) ',pairs[0][1]):
        pairs = [(pairs[0][0],pairs[0][1].split(' ',1)[1])]
    for label in ('Nomes antes do casamento','Nomes após o casamento'):
        if not pairs and fields[label]:
            pairs = [v.split(' / ') for v in fields[label]]
    if not pairs and len(fields['Nome de solteiro(a)'])==2:
        pairs = [fields['Nome de solteiro(a)']]
    if not pairs:
        pairs = [re.findall(r'(?im)^(?:c[oô]njuge|nubente) *[12]? *[:—] *('+NAME+r') *$',text)]
    names = pairs[0]
    if (len(pairs)!=1 or len(names)!=2 or len(set(n.upper() for n in names))!=2
            or any(not re.fullmatch(NAME,n) or re.search(r'(?i)\b(filiaç[aã]o|testemunhas?|pais|matr[ií]cula|regime|nascimento|casamento|cart[oó]rio|filh[oa])\b',n) for n in names)):
        alerts.append(f'- {ref} — conferir nomes dos cônjuges no original.')
        return False
    number = next(iter(ids),'')
    key = ('via',ref)
    rows = ['- Cônjuges — '+' / '.join(names)]
    if number:
        rows.append('- Matrícula — '+number)
        if number[14] in '23' and civil.dv(number[:30])==number[-2:]:
            key = ('id',number)
        else:
            alerts.append(f'- {ref} — conferir matrícula antes de agrupar vias.')
    elif books:
        rows.extend(books[0])
        if len(fields['Cartório'])==1:
            key = ('papel',fields['Cartório'][0].upper(),tuple(books[0]),tuple(sorted(n.upper() for n in names)))
    if len(fields['Nome de solteiro(a)'])==2 and not fields['Nomes antes do casamento']:
        fields['Nomes antes do casamento'].append(' / '.join(fields['Nome de solteiro(a)']))
    for date in re.findall(r'(?i)data do casamento[ :—]+(\d\d/\d\d/\d{4})\b',text):
        fields['Data do casamento'].append(date)
    for label in ('Data do casamento','Data do registro','Regime de bens','Nomes antes do casamento','Nomes após o casamento','Nome adotado','Cartório'):
        rows.extend('- '+label+' — '+v for v in dict.fromkeys(fields[label]))
    for note in civil.notes(text):
        rows.append('- Anotação — '+note+' (conferir no original)')
    rows_by_source, cpfs, issues = groups.setdefault(key,({},defaultdict(set),{}))
    issues[ref] = civil.issue_dates(text)
    rows_by_source.setdefault(tuple(rows),[]).append(ref)
    for name, raw in people:
        num = re.sub(r'\D','',raw or '')
        if cpfcheck.valid(num):
            cpfs[norm(name)].add((num,ref))
    return True


def timeline(issues, alerts, today, limit=None):
    dated, pending = [], []
    for ref, candidates in issues.items():
        if len(candidates)!=1:
            options = ', '.join(d.strftime('%d/%m/%Y') for d in sorted(candidates))
            reason = 'datas divergentes — '+options if options else 'emissão não identificada'
            pending.append(f'- {ref} — {reason}.')
            alerts.append(f'- {ref} — {reason}. Conferir emissão.')
            continue
        day, evidence = next(iter(candidates.items()))
        if day>today:
            pending.append(f'- {ref} — data futura {day:%d/%m/%Y}.')
            alerts.append(f'- {ref} — conferir data futura de emissão.')
            continue
        strong = 'emissão expressa' in evidence or 'assinatura eletrônica' in evidence
        dated.append((day,ref,strong,' e '.join(sorted(evidence))))
    newest = max((d for d,_,strong,_ in dated if strong),default=None)
    out = [f'\n#### Histórico das vias · referência {today:%d/%m/%Y}\n']
    for day,ref,strong,source in sorted(dated):
        age = (today-day).days
        mark = ' **Mais recente com evidência de emissão**' if strong and day==newest else ''
        if not strong:
            mark = ' [PROVÁVEL] Conferir no original.'
        if limit is not None and strong and age>limit:
            mark += f' Acima do prazo informado de {limit} dias.'
        out.append(f'- {day:%d/%m/%Y} · {age} dias · {ref} · {source}.{mark}')
    if pending:
        out.extend(['\n**Vias sem data de emissão segura**',*pending])
    return out


def render(groups, alerts, identities=None, today=None, limit=None):
    from datetime import date
    today = today or date.today()
    if not groups:
        return []
    out = ['> O assento documenta o casamento. Confira averbações antes de concluir o estado civil atual.']
    for i,(key,(versions,cpfs,issues)) in enumerate(groups.items(),1):
        out.append(f'\n### Casamento {i}\n')
        refs = ', '.join(sorted(r for v in versions.values() for r in v))
        out.append('- Fontes — '+refs)
        if key[0]=='papel' and sum(map(len,versions.values()))>1:
            alerts.append('- '+refs+' — possível mesmo assento sem matrícula. Conferir agrupamento.')
        fields = defaultdict(dict)
        for rows,sources in versions.items():
            for row in rows:
                label,_,value = row.partition(' — ')
                stored, origins = fields[label].setdefault(norm(value), (row,[]))
                origins.extend(sources)
                if label=='- Cônjuges' and len(sources)>1:
                    fields[label][norm(value)] = (row,origins)
        for label,values in fields.items():
            if len(values)>1 and label not in ('- Cartório','- Nome de solteiro(a)','- Anotação'):
                alerts.append(f'- {refs} — conferir variações entre vias em {label[2:]}.')
            for row,sources in values.values():
                out.append(row+' ('+', '.join(sorted(sources))+')' if len(sources)<sum(map(len,versions.values())) else row)
        for name,entries in cpfs.items():
            nums = {num for num,_ in entries}
            if len(nums)>1 or any(nums.intersection(n for n,_ in other) for k,other in cpfs.items() if k!=name):
                alerts.append(f'- {refs} — associação de CPF ambígua para {name}.')
                continue
            for person,kind,ref in (identities or {}).get(next(iter(nums)),[]):
                if norm(person)==name:
                    out.append(f'- {person} — {kind} ({ref}) · CPF e nome coincidentes com '+', '.join(sorted(r for _,r in entries)))
                else:
                    alerts.append(f'- {ref} — CPF coincidente com {refs}, mas nome diferente. Conferir.')
        out.extend(timeline(issues,alerts,today,limit))
    return out
