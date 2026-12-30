"""Avisos informativos por via, calculados no dia local da geração."""
from datetime import date, datetime
import re
from quality import norm
import cnhcheck

PRAZO_AVISO = 30
DATA = r'\b\d{2}[/.-]\d{2}[/.-]\d{4}\b'
CARTEIRA = r'\b(?:CARTEIRA|CARTEIRINHA|CEDULA DE IDENTIDADE|CARTAO DE IDENTIFICACAO|CIN|RG|PASSAPORTE|CRACHA)\b'
ROTULO = r'(?:4B[ .-]*)?(?:DATA (?:DE )?)?(?:VALIDADE|VALID[AO] ATE|EXPIRACAO|VENCIMENTO(?: DA CARTEIRA)?|DATE OF EXPIRY)(?: ATE)?'


def parse(value):
    try:
        return datetime.strptime(re.sub('[.-]','/',value),'%d/%m/%Y').date()
    except ValueError:
        return None


def extract(text,license_page):
    lines=[s.strip(' *|•:—-') for s in norm(text).splitlines() if s.strip()]
    for i,line in enumerate(lines):
        nxt=lines[i+1] if i+1<len(lines) else ''
        if license_page and 'VALIDADE' in line and ('REGIST' in line or 'EMISSAO' in line):
            dates=re.findall(DATA,nxt)
            if len(dates)==2:
                yield dates[1 if 'EMISSAO' in line else 0]
            continue
        match=re.fullmatch(ROTULO+r'[ :.*|—-]*('+DATA+r')?',line)
        if match:
            if match[1]:
                yield match[1]
            elif re.fullmatch(DATA,nxt):
                yield nxt


def notice(body,summary='',today=None):
    main=re.sub(r'<details\b[^>]*>.*?</details>','',body,flags=re.S|re.I)
    license_page=cnhcheck.recognized(main) or 'CNH — resumo' in summary
    if not license_page and not re.search(CARTEIRA,norm(main)):
        return ''
    if re.search(r'\b(?:BOLETO|FATURA|DUPLICATA|LINHA DIGITAVEL|PARCELAS?)\b',norm(main)):
        return ''
    values=list(extract(main,license_page))
    ambiguous=False
    if license_page:
        for field in re.findall(r'(?m)^- \*\*Validade\*\* (.+)$',summary):
            if re.fullmatch(DATA,field):
                values.append(field)
            else:
                ambiguous=True
    unknown='Validade inconclusiva. Confira a data no original.'
    if not values:
        return unknown if ambiguous else ''
    for alternative in re.findall(r'<details\b[^>]*>.*?</details>',body,re.S|re.I):
        values.extend(extract(alternative,license_page))
    parsed={parse(v) for v in values}
    today=today or date.today()
    dates=sorted(parsed-{None})
    if len(dates)>1:
        options=' ou '.join(d.strftime('%d/%m/%Y') for d in dates)
        status='via vencida em todas as leituras possíveis' if dates[-1]<today else 'situação a conferir'
        return f'Validade inconclusiva ({options}) — {status} em {today:%d/%m/%Y}. Confira a data no original.'
    if len(dates)==1 and None in parsed and not parse(values[0]):
        status='via vencida nessa hipótese' if dates[0]<today else 'situação a conferir'
        return f'Validade inconclusiva. [PROVÁVEL] {dates[0]:%d/%m/%Y} por leitura alternativa — {status} em {today:%d/%m/%Y}. Confira no original.'
    if not dates or ambiguous:
        return unknown
    expiry=dates[0]
    days=(expiry-today).days
    if days>PRAZO_AVISO:
        return ''
    label='CNH' if license_page else 'Carteira ou documento'
    stamp=expiry.strftime('%d/%m/%Y')
    prefix=f'{label} · referência em {today:%d/%m/%Y} — '
    if days>0:
        return prefix+f'esta via vence em {stamp} (faltam {days} dias).' if days>1 else prefix+f'esta via vence amanhã ({stamp}).'
    if days==0:
        return prefix+f'esta via vence hoje ({stamp}).'
    result=prefix+f'a validade impressa terminou em {stamp}.'
    if license_page:
        result+=' O vencimento por si só não impede o uso como identificação, salvo baixa definitiva.'
        if days < -30:
            result+=' Já passaram mais de 30 dias. Antes de dirigir, confira se a habilitação foi renovada.'
        else:
            result+=' Confira a renovação. O art. 162, V, do CTB trata de dirigir com a CNH vencida há mais de 30 dias.'
    return result


def page_notes(raw,summary):
    chunks=re.split(r'(?m)^## Página (\d+) *$',raw)
    extra=re.split(r'(?m)^### Página (\d+) *$',summary)
    summaries=dict(zip(extra[1::2],extra[2::2]))
    pages=list(zip(chunks[1::2],chunks[2::2])) or [('1',raw)]
    for number,body in pages:
        message=notice(body,summaries.get(number,summary if len(pages)==1 else ''))
        if message:
            yield f'> Página {number} · {message}'


def disputed(dates, issue, text):
    """Ordenar apenas alternativas reais. A proximidade não confirma o vencimento."""
    choices=sorted(set(dates))
    options=' ou '.join(d.strftime('%d/%m/%Y') for d in choices)
    fallback='[DIVERGENTE] '+options+'. Conferir no original.'
    start=parse(issue) if re.fullmatch(DATA,issue) else None
    if (not start or len(choices)<2 or choices[0]<=start
            or re.search(r'\b(?:SEGUNDA|2[ªA°]?)\s*VIA\b|\bPPD\b',norm(text))):
        return fallback
    # Janelas de comparação, sem inferir a idade, o prazo legal ou a data do exame.
    periods=(5,) if start<date(2021,4,12) else (3,5,10)
    ranked=[]
    for years in periods:
        try:
            anniversary=start.replace(year=start.year+years)
        except ValueError:
            continue
        distances=[abs((d-anniversary).days) for d in choices]
        for d,days in zip(choices,distances):
            if days<=30:
                tier=0 if days<=2 else 1 if days<=7 else 2
                ranked.append((tier,days,d,years))
    ranked.sort()
    if not ranked or ranked[0][0]==2 or (len(ranked)>1 and ranked[0][0]==ranked[1][0]):
        return fallback
    _,days,best,years=ranked[0]
    unit='dia' if days==1 else 'dias'
    return (f'[DIVERGENTE] {options}. [PROVÁVEL] {best:%d/%m/%Y} '
            f'(diferença de {days} {unit} em relação a {years} anos da emissão). Conferir no original.')
