"""Organização auxiliar dos campos, sem alterar a transcrição."""
import re
import habilitacao
import cnh_admin
import modelo_cnh
import quality
from quality import norm

def summarize(raw):
    analysis,_ = cnh_admin.prepare(raw)
    s=re.sub(r'<details>.*?</details>','',analysis,flags=re.S)
    legacy=quality.old_license(analysis) if quality.cnh(raw) or ("REGISTRO" in analysis and "HABILITA" in analysis and "IDENTIDADE" in analysis) else []
    if not legacy and not quality.cnh(s) and not modelo_cnh.classify(s):
        if 'REGISTRO DE IMOVEIS' in quality.norm(s):
            m=re.search(r'MATRICULA\s*N?[°ºO.]?\s*([\d.]+\d)',quality.norm(s))
            if m:return '## Matrícula '+m[1]+' — conferir no original\n\n'+raw
        return raw
    rows=[]
    def field(label,value):
        if value:rows.append((label,value))
    dates=r'\d{2}/\d{2}/\d{4}'
    lines=[x.strip(' |') for x in s.splitlines() if x.strip()]
    for k,v in legacy:field(k,v)
    for i,line in enumerate([] if legacy else lines):
        if 'NOME E' in quality.norm(lines[i-1]) and not re.search(dates,line) and re.fullmatch(r"[A-ZÀ-Ü '’-]{8,}",line):
            field('Nome para conferência',line)
        if 'NACIONALIDADE' in lines[i-1] and 'BRASILEIRO(A)' in line:field('Nacionalidade','BRASILEIRO(A)')
        prev=norm(lines[i-1]) if i else ''
        ds=re.findall(dates,line)
        if 'SOBRENOME' in prev and len(ds)==1:
            name=line.split(ds[0])[0].strip(' |')
            if re.fullmatch(r"[A-ZÀ-Ü '’-]{6,}",name):field('Nome',name)
            field('Primeira habilitação',ds[0])
        if 'NASCIMENTO' in prev and len(ds)==1:field('Nascimento',ds[0])
        if 'VALIDADE' in prev and len(ds)==2 and not quality.warnings(line):
            if 'EMISSAO' in prev:
                field('Emissão',ds[0])
                field('Validade',ds[1])
            elif 'REGISTRO' in prev and 'HAB' in prev:
                field('Validade',ds[0])
                field('Primeira habilitação',ds[1])
                number=re.match(r'(\d{11})\b',line)
                if number:
                    field('Registro',number[1])
        m=re.search(r'(\d{3}\.\d{3}\.\d{3}-\d{2})[ |]+(\d{11})[ |]+([A-E]{1,2})\b',line)
        if re.search(r'\b4D[ .:-]*CPF.*\b5\b.*REGISTRO',prev):
            m=re.match(r'(\d{3}\.?\d{3}\.?\d{3}-?\d{2})[ |]+(\d{11})\b(?:[ |]+(A[B-E]|[A-E])\b)?',line)
            if m:
                field('CPF',m[1])
                field('Registro',m[2])
                if re.search(r'\b9[ .:-]*CAT',prev):
                    field('Categoria',m[3])
        elif m and 'CPF' in prev:
            for label,v in zip(['CPF','Registro','Categoria'],m.groups()):field(label,v)
        if 'NACIONALIDADE' in prev and line in ['BRASILEIRO','BRASILEIRA']:field('Nacionalidade',line)
        if 'FILIAÇÃO' in line.upper():
            names=quality.family_lines(lines)
            if names:field('Filiação',names)
            else:field('Filiação','Conferir no original. Leitura ambígua.')
    for alert in quality.warnings(s):field('Atenção',alert)
    rows=enrich(raw,rows)
    if not any(v.startswith('Possíveis documentos múltiplos') for k,v in rows):
        import validade
        alternatives=re.findall(r'<summary>Recorte da validade da CNH</summary>\s*~~~~text\nVALIDADE (\d{2}/\d{2}/\d{4})\n~~~~',raw)
        if len(alternatives)==1 and validade.parse(alternatives[0]):
            rows=[(k,'[PROVÁVEL] '+alternatives[0]+' por recorte. Conferir no original.')
                  if k=='Validade' and v.startswith('Data inválida') else (k,v) for k,v in rows]
        readings=[s,*re.findall(r'<details>(.*?)</details>',raw,re.S)]
        dates_seen={validade.parse(v) for part in readings for v in validade.extract(part,True)}
        dates_seen.discard(None)
        if len(dates_seen)>1:
            decision=validade.disputed(dates_seen,dict(rows).get('Emissão',''),s)
            rows=[(k,v) for k,v in rows if k!='Validade']
            rows.append(('Validade',decision))
        interpretation=habilitacao.interpret(raw,dict(rows))
        rows=[(k,v) for k,v in rows if k not in interpretation]
        rows.extend((k,v) for k,v in interpretation.items() if k in ('Categoria','Descrição da categoria'))
        rows.extend(habilitacao.observation_fields(interpretation))
    rows=['- **'+k+'** '+v for k,v in rows]
    if not rows:rows.append('- **Atenção** Campos ilegíveis. Conferir no original.')
    return '## CNH — resumo para conferência\n\n'+'\n'.join(dict.fromkeys(rows))+'\n\n> Confira os dados no original antes de usar em contrato.\n\n---\n\n'+raw

FAMILY = r'\b(?:FILIACAO|FILLACAO|FILILACAO)\b'
DATE = modelo_cnh.DATE
CATEGORY = r'(?:A[B-E]|[A-E])'
TRANS = str.maketrans('АВСЕНКМОРТХ','ABCEHKMOPTX')


def family(lines):
    """Lê apenas o bloco delimitado, sem inferir gênero ou parentesco pela ordem."""
    starts=[i for i,row in enumerate(lines) if re.search(FAMILY,norm(row)) and '/ FILIATION' not in norm(row)]
    if len(starts)!=1:
        return []
    parts=[]
    for row in lines[starts[0]+1:starts[0]+9]:
        if not row.strip():
            continue
        label=norm(row).translate(TRANS)
        if re.search(r'PERMISSAO|\bACC\b|CAT[ .]*HAB|REGISTRO|ASSINATURA DO PORTADOR',label):
            break
        if row.startswith('#') or 'FILIATION' in label:
            return []
        banner=re.search(r'VALIDA EM TODO\s+O TERRITORIO NACIONAL\s*(?:\d{8,11})?',label)
        if banner:
            row=row[banner.end():]
        # Texto gráfico ou assinatura na coluna esquerda, separado por espaço duplo.
        columns=re.split(r'\s{2,}',row.strip(' -|•'))
        if len(columns)>1 and (not columns[0].isupper() or 'LTDA' in columns[0]):
            row=columns[-1]
        row=' '.join(row.strip(' -|•').split())
        if not row or (not row.isupper() and len(parts)>=2):
            continue
        if not row.isupper() or not re.fullmatch(r"[A-ZÀ-Ü'’-]+(?: [A-ZÀ-Ü'’-]+){0,11}",row):
            return []
        parts.append(row)
    else:
        return []
    names=[]
    for part in parts:
        compact=part.replace(' ','')
        # Só juntar fragmentos internos se o próprio bloco confirmar a grafia.
        if ' ' in part and any(compact in other.split() for other in parts):
            part=compact
        if names and len(part)==1:
            if not any(names[-1].split()[-1]+part in other.split() for other in parts):
                return []
            names[-1]+=part
        elif names and (' ' not in part or names[-1].split()[-1] in ('DA','DE','DO','DOS','DAS')):
            names[-1]+=' '+part
        else:
            names.append(part)
    if not 1<=len(names)<=2 or any(' ' not in n for n in names):
        return []
    return names


def enrich(raw,rows):
    main=re.sub(r'<details>.*?</details>','',raw,flags=re.S)
    lines=[line.strip() for line in main.splitlines() if line.strip()]
    labels=[norm(line).translate(TRANS) for line in lines]
    if sum(bool(re.search(r'\bDATA NASCIMENTO\b|\b3 DATA, LOCAL',l)) for l in labels)>1:
        return [('Atenção','Possíveis documentos múltiplos. Confira os titulares separadamente.')]
    fields=dict(rows)
    alerts=[v for k,v in rows if k=='Atenção']
    fields.pop('Atenção',None)
    names=family(lines)
    if names:
        fields['Filiação']=' / '.join(names)
        alerts.append('Confira a grafia e a divisão da filiação no original.')
    for i,label in enumerate(labels[:-1]):
        next_line=labels[i+1].strip(' |')
        dates=re.findall(DATE,next_line)
        if re.fullmatch(r"[A-Z'-]+(?: [A-Z'-]+){1,10} +[-•] *NOME[• -]*",label):
            fields.setdefault('Nome',re.split(r' +[-•] *NOME',lines[i])[0].strip())
        if 'CPF' in label and re.fullmatch(r'\d{3}\.\d{3}\.\d{3}-\d{2}',next_line):
            fields.setdefault('CPF',next_line)
        if 'NASCIMENTO' in label and len(dates)==1 and not quality.warnings(dates[0]):
            if not fields.get('Nascimento') or fields['Nascimento'].startswith(dates[0]):
                fields['Nascimento']=dates[0]
            place=re.fullmatch(DATE+r'\s*,\s*([A-Z .\'-]+),\s*('+cnh_admin.UF+')',next_line)
            if place:
                fields['Naturalidade']=place[1].strip()
                fields['UF de nascimento']=place[2]
        if 'IDENTIDADE' in label and 'EMISSOR' in label:
            value=next_line
            if value in ('SSP','PC','DETRAN') and i+2<len(lines):
                value=labels[i+2].split()[0]+' '+value+' '+label.split()[-1]
            match=re.fullmatch(r'([A-Z]{0,2}[0-9][0-9.-]{3,14})\s+(SSP|PC|DETRAN)\s+([A-Z]{2})',value)
            if match and 'divergentes' not in fields.get('Identidade',''):
                rg,agency,state=match.groups()
                if not re.fullmatch(cnh_admin.UF,state):
                    alerts.append('UF do órgão emissor lida como '+state+'. Confira no original.')
                    state='UF a conferir'
                fields['Identidade']=rg+' · '+agency+'/'+state
        if 'LOCAL' in label and 'EMISSAO' in label and len(dates)==1 and not quality.warnings(dates[0]):
            fields.setdefault('Emissão',dates[0])
        if re.search(r'CAT[ .]*HAB',label) and 'REGISTRO' not in label:
            for candidate in labels[i+1:i+3]:
                if re.fullmatch(CATEGORY,candidate):
                    fields.setdefault('Categoria',candidate)
                    break
                if 'PERMISSAO' not in candidate:
                    break
    if 'Categoria' not in fields and fields.get('Registro') and fields.get('CPF'):
        # Campo 9 ausente na principal. Exigir os dois identificadores na mesma linha.
        candidates=set()
        for alt in re.findall(r'<details>(.*?)</details>',raw,re.S):
            for row in alt.splitlines():
                pattern=r'[ |]*'+re.escape(fields['CPF'])+r'[ |]+'+re.escape(fields['Registro'])+r'[ |]+('+CATEGORY+r')[ |]*'
                match=re.fullmatch(pattern,row)
                if match and re.search(r'\b9[ .:-]*CAT',norm(alt)):
                    candidates.add(match[1])
        if len(candidates)==1:
            fields['Categoria']=candidates.pop()+' (leitura alternativa, conferir no original)'
    if fields.get('Nome') and 'divergentes' not in fields['Nome']:
        for i,label in enumerate(labels):
            if i and 'ASSINATURA DO PORTADOR' in label:
                sign=lines[i-1].strip()
                if (re.fullmatch(r"[A-ZÀ-Ü][a-zà-ü]+(?: [A-ZÀ-Ü][a-zà-ü]+){1,8}",sign)
                        and norm(sign).split()[0]==norm(fields['Nome']).split()[0]
                        and norm(sign)!=norm(fields['Nome'])):
                    alerts.append('Possível divergência com a assinatura ('+sign+'). Confira o nome no original.')
                    fields['Nome para conferência']=fields.pop('Nome')
                    break
    if 'divergentes' in fields.get('Nome',''):
        for i,label in enumerate(labels[:-1]):
            if label.strip(' -•')=='NOME' and re.fullmatch(r"[A-Z'-]+(?: [A-Z'-]+){1,10}",labels[i+1]):
                fields['Nome para conferência']=lines[i+1]+' (leitura principal, conferir no original)'
                break
    return list(fields.items())+[('Atenção',v) for v in alerts]
