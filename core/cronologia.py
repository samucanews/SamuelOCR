"""Linha do tempo local. Não atribuir datas por nome de arquivo ou pela data atual."""
from dataclasses import dataclass
from datetime import date,time
import re
import sobreposicao
import cnhcheck

STAMP=re.compile(r'^\s*\[?(\d{4}-\d\d-\d\d|\d{1,2}/\d{1,2}/\d{4})[T ](\d\d:\d\d:\d\d)\]?\s+(.+)$')
ROW=re.compile(r'^\| (\d+) \| `([a-z0-9.-]+|—)` \| (—|\d\d:\d\d:\d\d) \| [^|\n]+ \| ([^|\n]*) \|$',re.M)


@dataclass(frozen=True)
class Event:
    ref: tuple
    day: date | None
    clock: str
    text: str
    issues: str

    def pending(self):
        try:
            time.fromisoformat(self.clock)
        except ValueError:
            return True
        return not self.day or 'horário divergente' in self.issues or 'hora inválida' in self.issues


def single_day(line):
    dates=sobreposicao.days(line)
    for token in re.findall(r'\b\d{4}-\d\d-\d\d\b',line):
        try:
            dates.add(date.fromisoformat(token))
        except ValueError:
            pass
    return next(iter(dates)) if len(dates)==1 else None


def collect(origin,body,summary):
    main=re.sub(r'<details\b[^>]*>.*?</details>','',body,flags=re.S|re.I).strip()
    rows=ROW.findall(summary)
    if rows:
        # A data deve ocorrer em cada linha temporal. Uma lacuna não desloca o dia seguinte.
        stamps=[line for line in main.splitlines() if re.search(r'(?<!\d)\d\d:\d\d:\d\d(?!\d)',line)]
        aligned=len(stamps)==len(rows)
        mixed=len({single_day(line) for line in stamps}-{None})>1
        result=[]
        for i,(n,host,clock,status) in enumerate(rows):
            day=single_day(stamps[i]) if aligned else None
            if day and mixed and clock not in stamps[i]:
                day=None
            result.append(Event((origin,n),day,clock,host,status))
        return result
    if cnhcheck.recognized(main):
        return []
    result=[]
    for n,line in enumerate(main.splitlines(),1):
        match=STAMP.match(line)
        if match:
            result.append(Event((origin,str(n)),single_day(match[1]),match[2],match[3],''))
    return result if len(result)>=2 else []


def render(events,links):
    if not events:
        return []
    # Compartilhar uma linha somente dentro de uma sobreposição conhecida.
    # Preservar ocorrências repetidas no mesmo arquivo e quaisquer conflitos.
    groups={e.ref:[e] for e in events}
    related=set()
    for a,b in links:
        if a not in groups or b not in groups:
            continue
        related.update((a,b))
        x,y=groups[a],groups[b]
        if x is y or {e.ref[0] for e in x} & {e.ref[0] for e in y}:
            continue
        p,q=x[0],y[0]
        if p.pending() or q.pending() or p.text=='—' or (p.day,p.clock,p.text)!=(q.day,q.clock,q.text):
            continue
        x.extend(y)
        for e in y:
            groups[e.ref]=x
    rows=[g for key,g in groups.items() if key==g[0].ref]
    ordered=sorted((g for g in rows if not g[0].pending()),key=lambda g:(g[0].day,g[0].clock))
    pending=[g for g in rows if g[0].pending()]
    merged=len(events)-len(rows)
    label='repetição agrupada' if merged==1 else 'repetições agrupadas'
    output=[f'- {len(events)} registros de origem · {len(ordered)} linhas em ordem cronológica · {len(pending)} sem posição segura · {merged} {label}.',
            '- Horários conforme exibidos, sem conversão de fuso. Sobreposições são indícios. Consulte as fontes antes de contar eventos únicos.']
    for title,items in [('Ordem crescente',ordered),('Data ou horário a conferir',pending)]:
        if not items:
            continue
        output.extend(['','### '+title,''])
        for group in items:
            e=group[0]
            day=e.day.strftime('%d/%m/%Y') if e.day else 'Data incerta'
            locations=' / '.join(f'{v.ref[0]} · linha {v.ref[1]}' for v in group)
            check='[CONFERIR] ' if e.pending() or any('[CONFERIR]' in v.issues for v in group) else ''
            mark=' · possível sobreposição' if e.ref in related else ''
            text=e.text.replace('`','ˋ')
            output.append(f'- {check}{day} {e.clock} — `{text}` — {locations}{mark}')
    return output
