"""Referência: https://www.gov.br/receitafederal/pt-br/assuntos/educacao-fiscal/educacao-fiscal/publicacoes/folhetos/cpf.pdf"""
import re
from quality import norm
REGIONS=['RS','DF GO MT MS TO','AC AM AP PA RO RR','CE MA PI','AL PB PE RN','BA SE','MG','ES RJ','SP','PR SC']
STATES=set(' '.join(REGIONS).split())
NAMES=dict(zip('AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO'.split(),
'Acre|Alagoas|Amapá|Amazonas|Bahia|Ceará|Distrito Federal|Espírito Santo|Goiás|Maranhão|Mato Grosso|Mato Grosso do Sul|Minas Gerais|Pará|Paraíba|Paraná|Pernambuco|Piauí|Rio de Janeiro|Rio Grande do Norte|Rio Grande do Sul|Rondônia|Roraima|Santa Catarina|São Paulo|Sergipe|Tocantins'.split('|')))
def valid(num):
    if not re.fullmatch('[0-9]{11}',num) or len(set(num))==1:return False
    for n in (9,10):
        r=sum(int(v)*(n+1-i) for i,v in enumerate(num[:n]))%11
        if int(num[n])!=(0 if r<2 else 11-r):return False
    return True

def issuer(s):
    t=norm(s)
    if not (re.search(r'\bCNH\b|HABILITA|DRIVER LICENSE',t) or ('REGISTRO' in t and 'VALIDADE' in t and 'IDENTIDADE' in t)):return None
    found=set(re.findall(r'\bDETRAN[ /.-]*([A-Z]{2})\b|\bUF (?:DE )?EMISSAO[ :/.-]+([A-Z]{2})\b',t))
    states={v for pair in found for v in pair if v in STATES}
    lines=t.splitlines()
    for i,line in enumerate(lines):
        if 'EMISSOR' in line and 'SSINATURA' in line:
            for row in lines[i+1:i+5]:
                states.update(code for code,name in NAMES.items() if norm(name)==row.strip())
        if 'LOCAL' in line and ('EMISSAO' in line or 'EXPEDICAO' in line):
            for row in lines[i:i+2]:
                states.update(v for v in re.findall(r'[,/-]\s*([A-Z]{2})\b(?=\s*(?:\d{2}/|$|\)))',row) if v in STATES)
    return next(iter(states)) if len(states)==1 else None

PAT=re.compile(r'(?<![\w/])(?:[0-9]{3}(?:[ \t]*[.,][ \t]*|[ \t]+)[0-9]{3}(?:[ \t]*[.,][ \t]*|[ \t]+)[0-9]{3}[ \t]*[-–. ]?[ \t]*[0-9]{2}|[0-9]{9}[ \t]*[-–. ][ \t]*[0-9]{2}|[0-9]{11})(?![\w/])')
label=r'\bC\.?P\.?F\.?(?:/CNPJ)?\b'
def scan(text):
    text=re.sub(r'(?<=\d)([.,–-])[ \t]*\r?\n[ \t]*(?=\d)',r'\1',text)
    text=re.sub(r'(?<=\d)[ \t]*\r?\n[ \t]*(?=[.,–-]\d)','',text)
    lines=text.splitlines()
    found={}
    for i,line in enumerate(lines):
        for m in PAT.finditer(line):
            before=norm(line[:m.start()]);v=m[0]
            if re.search(r'\d{2}[.,]\s*$',before) or re.match(r'\s*/\d{4}',line[m.end():]):continue
            num=re.sub(r'\D','',v)
            context=before if before.strip(' |(:-') or not i else norm(lines[i-1])
            explicit=re.search(label+r'(?:\s*(?:N[Oº°.]*)?\s*[:#|.()\-]*)\s*$',context)
            other=re.search(r'\b(?:TEL|TELEFONE|CELULAR|WHATSAPP|FONE|REGISTRO|PROTOCOLO|MATRICULA|CNPJ|RENAVAM|CONTA|CODIGO|CNH)\b[ .:º°|#-]*$',context)
            if i and v.isdigit() and not before.strip() and not explicit:
                header=norm(lines[i-1])
                if 'REGISTRO' in header and 'VALIDADE' in header and re.match(r'\s+\d{2}/\d{2}/\d{4}',line[m.end():]):
                    continue
            if other and not explicit and v.isdigit():continue
            definite=bool(explicit or re.search('[.,–-]',v))
            found[num]=found.get(num,False) or definite
    return found
def extract(t):return list(scan(t))
def cin_uf(t):
    if not ('IDENTIDADE' in t or 'PERSONAL NUMBER' in t) or 'CPF' not in t:return None
    ufs=set(re.findall(r'\bPC[ /-]?([A-Z]{2})\b',t)) & STATES
    ufs.update(k for k,v in NAMES.items() if re.search(r'POLICIA CIVIL DO ESTADO DE '+norm(v)+r'\b',t))
    return next(iter(ufs)) if len(ufs)==1 else None
def report(raw):
    items=[];possible=[];front=set()
    pages=re.split(r'(?m)^## Página \d+[ \t]*$',raw)
    for i,part in enumerate(pages):
        if not part.strip():continue
        page=i or 1
        main=re.sub(r'<details>.*?</details>','',part,flags=re.S)
        primary=scan(main)
        allnums=scan(part)
        t=norm(main)
        explicit=[n for n in primary if primary[n]]
        if re.search(r'\bCPF\b(?!/CNPJ)',t) and not primary:
            items.append(f'- Página {page} — CPF mencionado sem número completo na leitura principal. Conferir no original.')
        cin=cin_uf(t)
        if cin:front.update(explicit)
        certain=[n for n in allnums if allnums[n]]
        uf=(cin or issuer(main)) if len(certain)==1 and len(explicit)==1 else None
        doc='CIN' if cin else 'CNH'
        if len(certain)>1:items.append(f'- Página {page} — vários CPFs ou leituras divergentes. Confira os titulares. Comparação de UF omitida.')
        for num,identified in allnums.items():
            display=f'{num[:3]}.{num[3:6]}.{num[6:9]}-{num[9:]}'
            tag='' if num in primary else ' (somente na leitura alternativa)'
            ok=valid(num)
            if not identified:
                possible.append(f'- Página {page} · {num}{tag} — '+('dígitos compatíveis com CPF' if ok else 'não passa no cálculo de CPF')+'.')
                continue
            items.append(f'- Página {page} · **{display}**{tag}')
            if not ok:
                items.append('  - Dígitos verificadores inválidos. Confira a transcrição no original. Região não atribuída.')
                continue
            d=int(num[8]);states=REGIONS[d].split()
            items.append('  - Dígitos verificadores válidos.')
            items.append(f'  - 9º dígito **{d}** · {d or 10}ª Região Fiscal · '+', '.join(NAMES[u]+' ('+u+')' for u in states)+'.')
            if uf:
                verdict='incluída na região fiscal' if uf in states else 'fora da região fiscal indicada pelo CPF. Isso pode ocorrer normalmente'
                items.append(f'  - UF de emissão lida na {doc} — {uf}, {verdict}.')
            elif len(certain)==1 and re.search(r'\bCNH\b|HABILITA|DRIVER LICENSE',t):
                items.append('  - UF de emissão da CNH não identificada com segurança. Sem comparação.')
    mrz=[re.sub(r'\s','',line) for line in raw.splitlines() if 'IDBRA' in line and '<' in line]
    if len(front)==1 and mrz:
        n=next(iter(front))
        if all(n in line for line in mrz):items.append('- CIN — a sequência completa do CPF também aparece na zona de leitura mecânica (MRZ).')
        else:items.append('- CIN — confira o verso. A sequência do CPF não foi confirmada em todas as leituras da MRZ.')
    if possible:
        items+=['','### Números de 11 dígitos sem identificação segura','', 'Podem ser outros identificadores. Só use como CPF após conferir a origem.']+possible
    if not items:return ''
    return '## Conferência de CPF\n\n'+'\n'.join(items)+'\n\n> Validação matemática local. A região indica o cadastro inicial e pode diferir da UF de emissão. Não comprova leitura exata, autenticidade, titularidade ou situação cadastral. Receita Federal não consultada.\n\n'
