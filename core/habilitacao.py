"""Categorias e abreviaturas. Referências e limites em docs/Guia-Codigos-CNH.md."""
import re
from collections import defaultdict
from datetime import datetime
from quality import norm
import cnhcheck

CATEGORIES={
    'A':'Veículos motorizados de duas ou três rodas',
    'B':'Automóveis e outros veículos leves da categoria B',
    'C':'Veículos de carga acima de 3.500 kg e veículos da categoria B',
    'D':'Transporte de mais de oito passageiros e veículos das categorias B e C',
    'E':'Combinações de veículos enquadradas na categoria E',
    'ACC':'Autorização para conduzir ciclomotor',
}
for letter in 'BCDE':
    CATEGORIES['A'+letter]='Categorias A e '+letter+' combinadas'

CODES={
    'EAR':'Exerce atividade remunerada',
    'A':'Uso obrigatório de lentes corretivas',
    'B':'Prótese auditiva obrigatória',
    'C':'Acelerador à esquerda',
    'D':'Transmissão automática',
    'E':'Empunhadura, manopla ou pomo no volante',
    'F':'Direção hidráulica',
    'G':'Embreagem manual, embreagem automatizada ou transmissão automática',
    'H':'Acelerador e freio de acionamento manual',
    'I':'Comandos do painel adaptados ao volante',
    'J':'Comandos do painel adaptados aos membros inferiores ou a outras partes do corpo',
    'K':'Alavanca de câmbio prolongada e/ou almofadas fixas para ajustar altura ou profundidade',
    'L':'Pedais prolongados e assoalho elevado e/ou almofadas fixas para ajustar altura ou profundidade',
    'M':'Motocicleta com pedal de câmbio adaptado',
    'N':'Motocicleta com pedal adaptado para o freio traseiro',
    'O':'Motocicleta com manopla adaptada para o freio dianteiro',
    'P':'Motocicleta com manopla de embreagem adaptada',
    'Q':'Motocicleta com carro lateral ou triciclo',
    'R':'Motoneta com carro lateral ou triciclo',
    'S':'Motocicleta com troca automatizada de marchas',
    'T':'Proibição de dirigir em rodovias e vias de trânsito rápido',
    'U':'Proibição de dirigir depois do pôr do sol',
    'V':'Capacete com viseira protetora que preserve o campo visual',
    'X':'Outras restrições, sem detalhamento pelo código',
}
CHECK='Inconclusivo. Conferir no original'
ABSENT='Não identificado nesta leitura'
CAT=r'(?:ACC|A[B-E]|[A-E])'


def observed(text):
    lines=norm(text).splitlines()
    found=[]
    for i,line in enumerate(lines):
        m=re.match(r'^[ |•.\-]*(?:12[ .-]+)?OBSERVACOES\b[ :|.\-]*(.*)',line)
        if not m or 'OBSERVATIONS' in line:
            continue
        codes=[]
        for row in [m[1],*lines[i+1:i+6]]:
            row=row.strip(' |•;:.-')
            if not row:
                continue
            if re.match(r'(?:ASSINATURA|ASSINADO|LOCAL\b|DATA EMISSAO|DEPARTAMENTO|###)',row):
                break
            row=re.sub(r'\bEXERCE ATIV(?:IDADE)?\.? REMUNERADA\b','EAR',row)
            tokens=re.split(r'[\s,;/|·]+',row)
            if not all(re.fullmatch(r'[A-Z]|EAR',x) for x in tokens):
                break
            codes.extend(tokens)
        found.append(tuple(dict.fromkeys(codes)))
    return found


def interpret(body,fields):
    main=re.sub(r'<details>.*?</details>','',body,flags=re.S)
    lines=norm(main).translate(str.maketrans('АВСЕНКМОРТХ','ABCEHKMOPTX')).splitlines()
    categories=set()
    for i,line in enumerate(lines):
        m=re.search(r'\b(?:CAT[ .]*HAB(?:ILITACAO)?|CATEGORIA)\b[ .:|\-]*('+CAT+r')?[ |]*$',line)
        if not m:
            continue
        if m[1]:
            categories.add(m[1])
        elif i+1<len(lines):
            row=lines[i+1].strip(' |')
            if 'REGISTRO' in line:
                match=re.search(r'\d{11}[ |]+('+CAT+r')$',row)
                if match:
                    categories.add(match[1])
            elif row in CATEGORIES:
                categories.add(row)
    existing=fields.get('Categoria','')
    candidate=existing.split(' ')[0]
    if candidate in CATEGORIES and any(re.search(r'CAT[ .]*HAB|CATEGORIA',l) for l in lines):
        categories.add(candidate)
    for part in re.findall(r'<details>(.*?)</details>',body,re.S):
        if categories:
            other=interpret(part,{})['Categoria']
            if other in CATEGORIES:
                categories.add(other)
    if any(re.fullmatch(r'\s*ACC[ :|]+ACC\s*',l) for l in lines) and not categories:
        categories.add('ACC')
    category=next(iter(categories)) if len(categories)==1 and 'divergentes' not in existing else ''
    values=observed(main)
    alternatives=[c for part in re.findall(r'<details>(.*?)</details>',body,re.S) for c in observed(part) if c]
    codes=values[0] if len(values)==1 else ()
    conflict=any(set(c)!=set(codes) for c in alternatives)
    unknown=conflict or not codes or any(c not in CODES for c in codes)
    def status(code):
        if conflict:
            return CHECK
        if code in codes:
            return 'Sim'
        return CHECK if unknown else ABSENT
    result={'Categoria':category or CHECK}
    if category:
        result['Descrição da categoria']=CATEGORIES[category]
        if 'alternativa' in existing:
            result['Categoria']=existing
    result['Observações']=' · '.join(codes) if codes else CHECK
    if conflict:
        result['Observações']+=' (leituras divergentes, conferir)'
    result['Lentes corretivas obrigatórias (A)']=status('A')
    result['Atividade remunerada (EAR)']=status('EAR')
    for c in codes:
        if c not in ('A','EAR'):
            result['Código '+c]=CHECK if conflict else CODES.get(c,CHECK)
    # O recorte cobre apenas a primeira letra. Não afirmar ausência de EAR.
    cropped=set(re.findall(r'<summary>Recorte das observações da CNH</summary>\s*~~~~text\nCódigo candidato · ([A-Z])\n~~~~',body))
    if len(cropped)==1 and not codes:
        code=cropped.pop()
        if code in CODES and not alternatives:
            result['Observações']=f'[PROVÁVEL] {code} — {CODES[code]}. Conferir no original.'
            if code=='A':
                result['Lentes corretivas obrigatórias (A)']='[PROVÁVEL] Conferir no original.'
        elif alternatives and any(code not in alt for alt in alternatives):
            result['Observações']='Leituras divergentes. Conferir no original.'
    return result


def observation_fields(fields):
    """Apresentação única para o resumo individual e o histórico consolidado."""
    raw=fields.get('Observações',CHECK)
    probable=raw.startswith('[PROVÁVEL]')
    codes=raw.removeprefix('[PROVÁVEL] ').split(' — ')[0].split(' · ')
    if 'divergent' in raw.lower():
        return [('Observações',raw+' [CONFERIR]')]
    if not all(c in CODES for c in codes):
        if raw==CHECK:
            return [('Observações','Não lidas. [CONFERIR] no original.')]
        return [('Observações',raw+' [CONFERIR]')]
    status='[PROVÁVEL] [CONFERIR] no original' if probable else 'Leitura direta do OCR'
    result=[('Observações', ' · '.join(codes)),
            ('Interpretação', ' / '.join(CODES[c] for c in codes)),
            ('Confirmação das observações',status)]
    if 'A' in codes and not probable:
        result.append(('Lentes corretivas obrigatórias (A)','Sim'))
    result.append(('Atividade remunerada (EAR)','Sim' if 'EAR' in codes and not probable else 'Não confirmada'))
    return result


def date_key(value):
    try:
        return datetime.strptime(value,'%d/%m/%Y')
    except ValueError:
        return datetime.max


def history(records,source):
    groups=defaultdict(list)
    for ref,fields,ids in records:
        cpfs=[n for k,n in ids if k=='CPF']
        reg=fields.get('Registro','')
        key=(cpfs[0],reg) if len(cpfs)==1 and cnhcheck.valid(reg) else ref
        groups[key].append((ref,fields))
    rows=[]
    for group in groups.values():
        ordered=sorted(group,key=lambda x:date_key(x[1].get('Emissão','')))
        names={v['Nome'] for _,v in ordered if v.get('Nome') and not norm(v['Nome']).startswith('CONF')}
        title=next(iter(names)) if len(names)==1 else 'Titular a conferir'
        rows.extend(['','### '+title,''])
        previous=None
        for ref,f in ordered:
            issue=f.get('Emissão','não identificada')
            expiry=f.get('Validade','não identificada')
            rows.append(f'- {source(ref)} · Emissão {issue} · Validade {expiry}')
            for k in ('Categoria','Descrição da categoria'):
                if k in f:
                    rows.append(f'  - {k} — {f[k]}')
            for k,v in observation_fields(f):
                rows.append(f'  - {k} — {v}')
            if previous and date_key(issue)!=datetime.max and date_key(previous.get('Emissão',''))!=datetime.max:
                if issue==previous['Emissão']:
                    rows.append('  - Mesma data de emissão. Conferir se são cópias da mesma via.')
                else:
                    rows.append('  - Nova emissão encontrada. Possível renovação ou segunda via.')
                for k in ('Categoria','Observações','Lentes corretivas obrigatórias (A)','Atividade remunerada (EAR)'):
                    old,new=previous[k],f[k]
                    if k=='Categoria':
                        old,new=old.split(' (')[0],new.split(' (')[0]
                    if old!=new and all(CHECK not in v and 'divergentes' not in v for v in (old,new)):
                        rows.append(f'  - Diferença de leitura em {k} — {old} → {new}. Conferir as duas vias.')
            previous=f
    if rows:
        rows.append('\n> Dados das vias apresentadas. Ausência de código no OCR não demonstra retirada de restrição ou de EAR.')
    return rows
