"""Seleção de leituras sem alterar os dígitos reconhecidos."""
from datetime import datetime
import re
from PIL import Image, ImageFilter, ImageOps
import numpy as np
import cpfcheck
import cnhcheck
from quality import norm

FIELDS = re.compile(r'\b(?:NOME|NASCIMENTO|CPF|IDENTIDADE|HABILITACAO|FILIACAO|REGISTRO|VALIDADE|EMISSAO|DETRAN|NACIONALIDADE|PERMISSAO|OBSERVACOES)\b')


def dates(text):
    result=set()
    for value in set(re.findall(r'\b\d{2}/\d{2}/\d{4}\b',text)):
        try:
            datetime.strptime(value,'%d/%m/%Y')
        except ValueError:
            continue
        result.add(value)
    return result


def score(text,confidence=0):
    if not text.strip():
        return -1
    t=norm(text)
    words=set(re.findall(r'\b[A-Z]{4,}\b',t))
    fields=set(FIELDS.findall(t))
    formatted=set(re.findall(r'\b\d{3}\.\d{3}\.\d{3}-\d{2}\b',t))
    cpfs=sum(cpfcheck.valid(v.replace('.','').replace('-','')) for v in formatted)
    numbers=set(re.findall(r'\b\d{11}\b',t))
    # Um dígito compatível melhora a escolha da imagem, sem classificar o campo.
    points=min(24,len(words)) + min(100,max(0,confidence))*min(1,len(words)/8)/5
    return (points + min(10,len(fields))*6 + min(6,len(dates(t)))*8 +
            22*min(cpfs,2) + 10*any(map(cnhcheck.valid,numbers)))


def monochrome(im):
    thumb=im.copy()
    thumb.thumbnail((200,200))
    return np.mean(np.ptp(np.asarray(thumb.convert('RGB')),axis=2))<7


def enhance(im):
    gray=im.convert('L')
    if max(im.size)>=1100 and monochrome(im):
        gray=gray.filter(ImageFilter.GaussianBlur(1))
    gray=ImageOps.autocontrast(gray,cutoff=1)
    if max(im.size)<1000:
        gray=gray.resize((gray.width*3,gray.height*3),Image.Resampling.LANCZOS)
    return gray.filter(ImageFilter.UnsharpMask(2,165,5))


def full_scan(page,obj):
    x,y,right,top=obj.get_bounds()
    width,height=page.get_size()
    return abs((right-x)*(top-y))>=.72*width*height


def transformed(page,obj):
    m=obj.get_matrix()
    return bool(page.get_rotation() or m.a<0 or m.d<0 or abs(m.b)+abs(m.c)>.02*(abs(m.a)+abs(m.d)))


def combine(selected, other, label):
    """Preserva tentativas distintas sem aninhar blocos de detalhes."""
    from forms import fold, plain
    result=selected
    for part in [plain(other),*re.findall(r'~~~~text\n(.*?)\n~~~~',other,re.S)]:
        if part.strip() and part.strip() not in result:
            result+=fold(part,label)
    return result


# Sinais de listas técnicas. Não alteram a pontuação de formulários e documentos.
_CLOCK=re.compile(r'(?<!\d)(\d{2}):(\d{2}):(\d{2})(?!\d)')
_LABEL=r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?'
_HOST=re.compile(r'(?<![\w.:-])(?:'+_LABEL+r'\.)+[a-z]{2,63}(?![\w.:-])',re.I|re.ASCII)


def technical_signals(text):
    clocks=_CLOCK.findall(text)
    valid=sum(int(h)<24 and int(m)<60 and int(s)<60 for h,m,s in clocks)
    hosts=sum(1 for m in _HOST.finditer(text) if len(m[0])<=253)
    return hosts,valid,len(clocks)-valid


def selection_scores(candidates):
    """Comparar as leituras da mesma imagem com uma única escala."""
    signals=[technical_signals(text) for text,_ in candidates]
    if (max((v+b for _,v,b in signals),default=0)<3
            or max((n for n,_,_ in signals),default=0)<2
            or any(len(set(FIELDS.findall(norm(text))))>=2 for text,_ in candidates)):
        return [score(*item) for item in candidates]
    # Premiar cobertura das duas colunas e penalizar relógios impossíveis.
    # A confiança do motor serve só de desempate, pois as escalas são distintas.
    return [4*hosts+4*valid+6*min(hosts,valid)-3*bad+max(0,min(conf,100))/101
            if text.strip() else -1
            for (text,conf),(hosts,valid,bad) in zip(candidates,signals)]


def _column(reading, pattern):
    """Coordenada vertical, valor e confiança do fragmento de origem."""
    return sorted((f.y,m[0].lower(),f.confidence or 0)
                  for line in reading.lines for f in line
                  for m in pattern.finditer(f.text) if len(m[0])<=253
                  and not re.fullmatch(r"\d{1,2}\.de",m[0],re.I))


def _valid_time(value):
    h,m,s=map(int,value.split(':'))
    return h<24 and m<60 and s<60


def compare_rows(readings, audit=None):
    """Alinhar listas de domínio e hora sem juntar linhas por índice."""
    if not readings or any(len(set(FIELDS.findall(norm(r.text))))>=2 for r in readings):
        return []
    if audit is None:
        audit=[]
    clocks=[_column(r,_CLOCK) for r in readings]
    hosts=[_column(r,_HOST) for r in readings]
    base=max(clocks,key=lambda col:(sum(_valid_time(v) for _,v,_ in col),len(col)))
    if len(base)<3 or not any(len(col)>=3 for col in hosts):
        return []
    ys=np.array([y for y,_,_ in base])
    gaps=np.diff(ys)
    step=float(np.median(gaps))
    if step<=0 or min(gaps)<step*.55:
        return []
    # Células mutuamente exclusivas. Não deslocar as demais se faltar uma linha.
    limits=np.minimum(np.r_[gaps[0],gaps],np.r_[gaps,gaps[-1]])*.39

    def align(columns):
        result=[]
        for col in columns:
            cells=[[] for _ in base]
            for y,value,confidence in col:
                pos=int(np.searchsorted(ys,y))
                for j in (pos-1,pos):
                    if 0<=j<len(ys) and abs(ys[j]-y)<limits[j]:
                        cells[j].append((value,confidence))
            result.append([cell[0] if len(cell)==1 else None for cell in cells])
        return result

    times=align(clocks)
    names=align(hosts)
    # Priorizar cobertura da coluna completa. Em empate manter a leitura principal.
    coverage=[sum(bool(v) for v in col) for col in names]
    if max(coverage)<max(3,len(base)*.65):
        return []
    priority=sorted(range(len(names)),key=lambda k:-coverage[k])
    # Usar a mesma janela vertical da célula, inclusive para domínios repetidos.
    weak_lines=set()
    for k,reading in enumerate(readings):
        if reading.engine not in ('Apple Vision','RapidOCR'):
            continue
        for line in reading.lines:
            if any(f.confidence is not None and f.confidence<50 for f in line):
                for f in line:
                    for m in _HOST.finditer(f.text):
                        j=int(np.argmin(abs(ys-f.y)))
                        if abs(ys[j]-f.y)<limits[j]:
                            weak_lines.add((k,j,m[0].lower()))
    rows=[]
    for j,(_,stamp,_) in enumerate(base):
        flags=[]
        def choose(columns,order,kind,valid):
            # Cada motor tem no máximo um voto. Se discordar de si mesmo, abstém-se.
            choices={}
            votes={}
            for k in order:
                cell=columns[k][j]
                if cell and valid(cell[0]):
                    choices.setdefault(cell[0],[]).append((k,cell[1]))
                    votes.setdefault(readings[k].engine,set()).add(cell[0])
            if not choices:
                flags.append(kind+' não lido')
                return '—',None
            # Empate mantém a prioridade anterior, sem inventar caracteres.
            value=max(choices,key=lambda v:sum(vs=={v} for vs in votes.values()))
            matches=choices[value]
            k,confidence=matches[0]
            # Uma alternativa fraca do próprio motor fica disponível para auditoria.
            # Nunca rebaixar conflitos entre motores ou horários discordantes.
            weak_noise=(kind=='domínio' and len(votes)==1 and len(choices)>1
                        and confidence>=85 and sum(score>=85 for _,score in matches)>=2
                        and all(score<40 for v,items in choices.items() if v!=value
                                for _,score in items))
            if weak_noise:
                audit.append(f'Linha {j+1} — domínio alternativo de baixa confiança — '+
                             ' / '.join(v for v in choices if v!=value))
            elif len(choices)>1:
                flags.append(kind+' divergente ('+' / '.join([v for v in choices if v!=value])+')')
            elif confidence<50:
                flags.append(kind+' com baixa confiança')
            elif len(matches)==1:
                # Horário com formato e intervalo válidos, sem concorrente.
                if kind!='horário' or confidence<90:
                    flags.append(kind+' em uma única leitura')
            elif kind=="domínio" and len(votes)==1 and min(score for _,score in matches)<85:
                flags.append(kind+' com confiança limitada em um único mecanismo')
            return value,k
        host,hk=choose(names,priority,'domínio',lambda v:True)
        if (hk,j,host) in weak_lines and not flags:
            flags.append('domínio em linha de baixa confiança')
        clock,tk=choose(times,range(len(times)),'horário',_valid_time)
        if not _valid_time(stamp):
            flags.append('hora inválida '+stamp)
        rows.append((host,clock,hk,tk,flags))
    return rows


def visual_groups(entries):
    """Comparar rótulos observados com o mesmo sufixo. Nunca gerar uma grafia nova."""
    groups={}
    for host,ref in entries:
        labels=host.lower().split('.')
        for i,label in enumerate(labels[:-1]):
            if len(label)<3 and i:
                continue
            key=label.replace('rn','m').translate(str.maketrans('il10','lllo'))
            suffix='.'.join(labels[i+1:])
            group=groups.setdefault((key,suffix),{})
            group.setdefault(label+'.'+suffix,[]).append(ref)
    return [g for g in groups.values() if len(g)>1]


def comparison_table(readings):
    audit=[]
    rows=compare_rows(readings,audit)
    if not rows:
        return ''
    for group in visual_groups((r[0],j) for j,r in enumerate(rows)):
        for spelling,positions in group.items():
            other=' / '.join(v for v in group if v!=spelling)
            for j in positions:
                rows[j][-1].append('grafia semelhante a '+other)
    used=sorted({k for _,_,h,t,_ in rows for k in (h,t) if k is not None})
    lines=['## Comparação de domínio e horário','',
           '> Leituras por posição. As linhas seguem a ordem da imagem. Cada mecanismo tem até um voto por campo. Confira as alternativas no original.','']
    for k in used:
        lines.append(f'- L{k+1} — {readings[k].engine} · {readings[k].variant}')
    lines.extend(['','| Linha | Domínio | Horário | Fontes (domínio / hora) | Conferência |',
                  '|---|---|---|---|---|'])
    for n,(host,clock,h,t,flags) in enumerate(rows,1):
        origin=' / '.join('—' if k is None else f'L{k+1}' for k in (h,t))
        status='[CONFERIR] '+', '.join(flags) if flags else '—'
        lines.append(f'| {n} | `{host}` | {clock} | {origin} | {status} |')
    if audit:
        lines.extend(['','**Alternativas para auditoria**','',*['- '+note for note in audit]])
    return '\n'.join(lines)
