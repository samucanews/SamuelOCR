"""Filtra ocorrências administrativas apenas na cópia usada pelos validadores."""
import re
import modelo_cnh
from quality import norm

UF = r'(?:AC|AL|AP|AM|BA|CE|DF|ES|GO|MA|MT|MS|MG|PA|PB|PR|PE|PI|RJ|RN|RS|RO|RR|SC|SP|SE|TO)'
FORM = re.compile(r'\b'+UF+r'[ .-]*\d{9}\b', re.I)
TOKEN = re.compile(r'(?<![\w/])(?:\d{9}[ .-]?\d{2}|\d{9,10})(?![\w/])')
SIDE = r'TERRITORIO NACIONAL|PROIBIDO PLASTIFICAR'
LABEL = re.compile(r'\b(ESPELHO|CODIGO DE SEGURANCA|(?:FORMULARIO )?RENACH)[ :#.-]*$')
PERSON = r'\b(?:C\.?P\.?F|REGISTRO|IDENTIDADE)\b'
SEC = 'Código de segurança'
MIRROR = 'Espelho'
RENACH = 'Formulário RENACH'


def filter_reading(text, infer, known, notes, alternative=False, degraded=False):
    lines = text.splitlines(keepends=True)
    normalized = [norm(line).strip() for line in lines]
    fragments = set()
    for i,line in enumerate(lines):
        if i in fragments:
            lines[i] = re.sub(r'\S','#',line)
            continue
        before = ' '.join(normalized[max(0,i-5):i+1])
        after = ' '.join(normalized[i:i+4])
        prev = normalized[i-1] if i else ''
        footer = bool(re.search(r'DATA (?:DE )?EMISSAO|DETRAN|PLASTIFICAR|ASSINATURA DO EMISS|ASSINADO DIGITALMENTE|DEPARTAMENTO ESTADUAL DE TRANSITO',before)
                      or re.search(r',\s*'+UF+r'\b',normalized[i]))
        spans = []
        if infer and (footer or re.search(r',\s*'+UF+r'\b',prev) or re.search(r'EMISS|DETRAN',normalized[i])):
            for m in FORM.finditer(line):
                if not re.search(PERSON,norm(line[:m.start()])):
                    spans.append(m.span())
                    notes.add(RENACH)
        for m in TOKEN.finditer(line):
            if any(a<=m.start()<b for a,b in spans):
                continue
            prefix = norm(line[:m.start()]).strip()
            label = LABEL.search(prefix or prev)
            digits = re.sub(r'\D','',m[0])
            if label:
                kind = {'ESPELHO':MIRROR,'CODIGO DE SEGURANCA':SEC}.get(label[1],RENACH)
            elif re.search(PERSON,prefix) or (not prefix.strip('| -*') and re.search(PERSON,prev)):
                continue
            elif degraded and len(digits)==11 and FORM.search(prefix) and re.search(modelo_cnh.DATE,line[m.end():]):
                kind = SEC
                known.add(digits)
            elif alternative and digits in known and not re.search(PERSON,prev) and (
                    footer or re.search(modelo_cnh.DATE,before) or 'DETRAN' in after or '</DETAILS>' in normalized[i+1:i+7]):
                kind = SEC
            elif not infer:
                continue
            elif len(digits)<=10 and (re.search(SIDE,prefix) or
                    (len(digits)==10 and digits in normalized and
                     any(digits in row and 'BRASILEIR' in row for row in normalized)
                     and (normalized[i]==digits or 'BRASILEIR' in normalized[i]))):
                kind = MIRROR
            elif len(digits)==11:
                partial = re.fullmatch(r'[A-Z]{1,2}\d{7,9}',normalized[i+1]) if i+1<len(lines) else None
                if footer and (FORM.search(after) or partial):
                    kind = SEC
                    if partial and not FORM.fullmatch(partial[0]):
                        fragments.add(i+1)
                        notes.add(RENACH+' (possível fragmento)')
                elif alternative and any(sum(a!=b for a,b in zip(digits,n))<=1 for n in known) and (
                        footer or (re.search(modelo_cnh.DATE,prev) and '</DETAILS>' in normalized[i+1:i+7])
                        or re.search('DETRAN|EMISS|M[I1]NAS GERA|ASSINATURA',after)):
                    kind = SEC
                else:
                    continue
                if not alternative:
                    known.add(digits)
            else:
                continue
            notes.add(kind+(' (possível fragmento)' if kind==MIRROR and len(digits)<10 else ''))
            spans.append(m.span())
        for start,end in sorted(spans,reverse=True):
            line = line[:start]+'#'*(end-start)+line[end:]
        lines[i] = line
    return ''.join(lines)


def prepare(raw):
    blocks = re.split(r'(?m)(^## Página \d+[ \t]*$)',raw)
    rows = []
    for i in range(0,len(blocks),2):
        parts = re.split(r'(<details\b[^>]*>.*?</details>)',blocks[i],flags=re.S|re.I)
        main = '\n'.join(parts[::2])
        model = modelo_cnh.classify(main)
        if not model:
            continue
        infer = model[0] in (modelo_cnh.CURRENT,'2006 a 2016','2017 a maio de 2022')
        degraded = bool(modelo_cnh.degraded(norm(main)))
        for alt in parts[1::2]:
            other = modelo_cnh.classify(alt)
            if other and other[1]!='Baixa' and other[0]!=model[0]:
                infer = degraded = False
        notes,known = set(),set()
        for j,part in enumerate(parts):
            parts[j] = filter_reading(modelo_cnh.labels(part),infer,known,notes,bool(j%2),degraded)
        blocks[i] = ''.join(parts)
        if notes:
            page = blocks[i-1].split()[-1] if i else '1'
            rows.append('- Página '+page+' · '+' · '.join(sorted(notes)))
    report = ''
    if rows:
        report = ('## Possíveis identificadores administrativos da CNH\n\n'+'\n'.join(rows)+
                  '\n\n> Trechos separados da análise de CPF e registro. Confira na transcrição original.\n\n')
    return ''.join(blocks),report
