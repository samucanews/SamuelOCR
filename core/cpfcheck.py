import contatos
import veiculos
import renavam
import cnhcheck
"""Referência: https://www.gov.br/receitafederal/pt-br/assuntos/educacao-fiscal/educacao-fiscal/publicacoes/folhetos/cpf.pdf"""
import re
import identificadores_veiculares as auxiliares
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
        if re.search(r'\bLOCA[LI]\b',line) and ('EMISSAO' in line or 'EXPEDICAO' in line):
            for row in lines[i:i+2]:
                states.update(v for v in re.findall(r'[,/-]\s*([A-Z]{2})\b(?=\s*(?:\d{2}/|$|\)))',row) if v in STATES)
    return next(iter(states)) if len(states)==1 else None

PAT=re.compile(r'(?<![\w/])(?:[0-9]{3}(?:[ \t]*[.,][ \t]*|[ \t]+)[0-9]{3}(?:[ \t]*[.,][ \t]*|[ \t]+)[0-9]{3}[ \t]*[-–. ]?[ \t]*[0-9]{2}|[0-9]{9}[ \t]*[-–. ][ \t]*[0-9]{2}|[0-9]{11})(?![\w/])')
label=r'\bC\.?P\.?F\.?(?:/CNPJ)?\b'
def scan(text):
    pages = re.split(r'(?m)^## Página [0-9]+[ \t]*$',text)
    if len(pages)>1:
        combined = {}
        for page in pages:
            for number,marked in scan(page).items():
                combined[number] = combined.get(number,False) or marked
        return combined
    original=text
    vehicle_numbers=None
    text=renavam.for_cpf(text)
    text=re.sub(r'(?m)^Faixa vermelha · [0-9]{11}$','',text)
    text=re.sub(r'(?<=\d)([.,–-])[ \t]*\r?\n[ \t]*(?=\d)',r'\1',text)
    text=re.sub(r'(?<=\d)[ \t]*\r?\n[ \t]*(?=[.,–-]\d)','',text)
    lines=text.splitlines()
    found={}
    license_page=None
    prev=''
    for i,line in enumerate(lines):
        for m in PAT.finditer(line):
            before=norm(line[:m.start()]);v=m[0]
            if re.search(r'\d{2}[.,]\s*$',before) or re.match(r'\s*/\d{4}',line[m.end():]):continue
            num=re.sub(r'\D','',v)
            context=before if before.strip(' |(:-') or not i else norm(lines[i-1])
            explicit=re.search(label+r'(?:\s*(?:N[Oº°.]*)?\s*[:#|.()\-]*)\s*$',context)
            if not explicit and contatos.non_fiscal(before,prev):continue
            # Só examinar identificadores veiculares quando sobrar candidato fiscal.
            if vehicle_numbers is None:
                vehicle_numbers={item['code'] for item in veiculos.security_codes(original)}
                vehicle_numbers.update(auxiliares.numeric_engines(original))
                if re.search(r'\bRENAVAM\b',original,re.I):
                    vehicle_numbers.update(item.number for item in renavam.readings(original))
                license_page=cnhcheck.recognized(text)
            if license_page:
                registration=cnhcheck.field(line,prev)
                if registration and registration.span('reg')==m.span():continue
            if num in vehicle_numbers:
                explicit = explicit or re.search(r'\bCPF\s*/\s*CNPJ[ :.|-]*$',context)
                if not explicit:
                    continue
            other=re.search(r'\b(?:TEL|TELEFONE|CELULAR|WHATSAPP|FONE|REGISTRO|PROTOCOLO|MATRICULA|CNPJ|RENAVAM|CONTA|CODIGO|CNH)\b[ .:º°|#-]*$',context)
            if i and v.isdigit() and not before.strip() and not explicit:
                header=norm(lines[i-1])
                if 'REGISTRO' in header and 'VALIDADE' in header and re.match(r'\s+\d{2}/\d{2}/\d{4}',line[m.end():]):
                    continue
            if other and not explicit and v.isdigit():continue
            definite=bool(explicit or re.search('[.,–-]',v))
            found[num]=found.get(num,False) or definite
        if line.strip():prev=line
    return found
def extract(t):return list(scan(t))
def cin_uf(t):
    if re.search(r'REGISTRO(?: GERAL)?\s+[A-Z]{1,2}[- .]?[0-9.]{5,15}',t):return None
    if not ('IDENTIDADE' in t or 'PERSONAL NUMBER' in t) or 'CPF' not in t:return None
    ufs=set(re.findall(r'\bPC[ /-]?([A-Z]{2})\b',t)) & STATES
    ufs.update(k for k,v in NAMES.items() if re.search(r'POLICIA CIVIL DO ESTADO DE '+norm(v)+r'\b',t))
    return next(iter(ufs)) if len(ufs)==1 else None
def cpf_fields(text):
    """Use explicit labels and the order of columns, never the order of pages."""
    prev = ''
    for line in norm(text).splitlines():
        if not line.strip():
            continue
        values = list(PAT.finditer(line))
        for index, match in enumerate(values):
            before = line[:match.start()]
            direct = re.search(label+r'[ :|.\-]*$',before)
            column = None
            if re.search(label,prev) and not PAT.search(prev):
                column = 1 if 'REGISTRO' in prev and prev.index('REGISTRO') < prev.index('CPF') else 0
            if direct or (index == column and not re.search('REGISTRO|ESPELHO|SEGURANCA',before) and ('REGISTRO' not in prev or len(values)>=2)):
                yield re.sub(r'\D','',match[0])
        prev = line

def crosscheck(part, main, primary, allnums, page):
    """Resolve evidence within one CNH page, keeping contradictory readings visible."""
    sources = [main]+re.findall(r'<details>(.*?)</details>',part,re.S)
    regs = [set(cnhcheck.numbers(s)) for s in sources]
    cpfs = [set(cpf_fields(s)) for s in sources]
    reg = set.union(*regs)
    cpf = set.union(*cpfs)
    uf = issuer(main)
    notes = []
    for n in sorted(set(allnums)|reg|cpf):
        ok_cpf, ok_reg = valid(n), cnhcheck.valid(n)
        if n in cpf and n not in reg:
            allnums[n] = True
            if n in cpfs[0]:
                primary[n] = True
        if n in reg:
            primary.pop(n,None)
            allnums.pop(n,None)
        if n in reg & cpf:
            reason = 'Rótulos CPF e registro conflitantes. Confira os dois campos no original.'
        elif ok_cpf and ok_reg:
            if n in reg:
                reason = 'Campo de registro da CNH. Não usar como CPF sem confirmação.'
            elif n in cpf:
                reason = 'Campo de CPF. Não usar como registro sem confirmação.'
            else:
                primary.pop(n,None)
                allnums.pop(n,None)
                reason = 'Campo incerto. Confira no original antes de usar.'
            reason = 'Passa nos dois cálculos. '+reason
        elif n in cpf and not ok_cpf and ok_reg or n in reg and not ok_reg and ok_cpf:
            reason = 'O cálculo compatível diverge do campo impresso. Confira no original.'
        else:
            continue
        if ok_cpf and uf:
            match = uf in REGIONS[int(n[8])].split()
            reason += f' Como CPF, 9º dígito {n[8]} e UF {uf} '+('coincidem' if match else 'divergem')+' na região fiscal. Indício auxiliar.'
        if n in (regs[0] | cpfs[0]) and any(n == re.sub(r'\D','',m[0]) for s in sources[1:] for m in PAT.finditer(s)):
            reason += ' Número repetido em leitura alternativa.'
        notes.append(f'- Página {page} · {n} — {reason}')
    return notes

def report(raw):
    items=[];possible=[];front=set();cross=[]
    contacts=[];payments=[]
    pages=re.split(r'(?m)^## Página \d+[ \t]*$',raw)
    for i,part in enumerate(pages):
        if not part.strip():continue
        page=i or 1
        main=re.sub(r'<details>.*?</details>','',part,flags=re.S)
        primary=scan(main)
        allnums=primary.copy() if main==part else scan(part)
        explicit=[n for n in primary if primary[n]]
        phones,keys=contatos.describe(part,page,NAMES,set(explicit))
        contacts.extend(phones)
        payments.extend(keys)
        if cnhcheck.recognized(main):
            cross.extend(crosscheck(part,main,primary,allnums,page))
            candidate=cnhcheck.contextual(main)
            if candidate and not allnums.get(candidate):
                allnums.pop(candidate,None)
        t=norm(main)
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
    if cross:
        items+=['','### Conferência cruzada entre CPF e registro da CNH','']+cross
    if possible:
        items+=['','### Números de 11 dígitos sem identificação segura','', 'Podem ser outros identificadores. Só use como CPF após conferir a origem.']+possible
    sections=''
    if contacts:
        sections+='## Dados de contato\n\n'+'\n'.join(contacts)+'\n\n'
    if payments:
        sections+='## Dados de pagamento\n\n'+'\n'.join(payments)+'\n\n> Comparação local. Cadastro da chave e titularidade não verificados.\n\n'
    if not items:return sections
    return sections+'## Conferência de CPF\n\n'+'\n'.join(items)+'\n\n> Validação matemática local. A região indica o cadastro inicial e pode diferir da UF de emissão. Não comprova leitura exata, autenticidade, titularidade ou situação cadastral. Receita Federal não consultada.\n\n'


# A comparação de documentos é independente da validação e da criação de perfis.
CPF_WARNING = 'CPF ambíguo ou com dígitos divergentes'
_DIRECT = re.compile(label+r'\s*(?:N[Oº°.]*\s*)?[:#|.\-– ]*\s*$')
_NAME = r"[A-Z][A-Z'\-]*(?:[ \t]+[A-Z][A-Z'\-]*){1,10}"
_NAMED = re.compile(r'(?:^|[|\n;])\s*(?:NOME(?: COMPLETO)?|TITULAR|CONTRIBUINTE|'
                    r'PROPRIETARI[OA]|REQUERENTE|RESPONSAVEL)\s*[:\-|]\s*('+_NAME+r')\s*[,;|\n\-]*\s*$')
_QUALIFIED = re.compile(r'(?:^|[:;\n])\s*('+_NAME+r'),\s*([^:;]{0,135})$')
_EXCLUDE = re.compile(r'\b(?:CPF|CNPJ|CARTORIO|ENDERECO|RUA|FILIA[CÇ]AO|NOME|'
                      r'REGISTRO|DOCUMENTO|TELEFONE|TESTEMUNHA|PROCURADOR|PREFEITURA|'
                      r'PROPRIETARIO|NASCIMENTO|CERTIDAO|TITULAR|INSCRICAO|MUNICIPIO)\b')
_QUALIFIER = re.compile(r'\b(?:BRASILEIR[OA]|SOLTEIR[OA]|CASAD[OA]|DIVORCIAD[OA]|VIUV[OA]|'
                        r'DESQUITAD[OA]|SEPARAD[OA]|INSCRIT[OA]|PORTADOR[A]?)\b')
_PERSON_FIELD = re.compile(r'(?m)^[ \t]*(DATA DE NASCIMENTO|NASCIMENTO|MAE|PAI|FILIACAO) *[:\-] *([^\n|;]+)')


def _bindings(text):
    """Só associa nome e CPF explícito no mesmo bloco curto de qualificação."""
    text = norm(text.replace('**',''))
    for token in PAT.finditer(text):
        before = text[max(0,token.start()-260):token.start()]
        direct = _DIRECT.search(before)
        if not direct:
            continue
        context = before[:direct.start()].rstrip()
        field = _NAMED.search(context)
        if not field:
            field = _QUALIFIED.search(context)
            if not field:
                continue
            rest = field[2]
            if rest and (not _QUALIFIER.search(rest) or re.search(
                    r'[;:\d]|\b(?:CPF|CNPJ|CONJUGE|REPRESENTAD[OA]|FILH[OA]|MAE|PAI|POR)\b',rest)):
                continue
        name = ' '.join(field[1].split())
        words = name.split()
        if (_EXCLUDE.search(name) or len([w for w in words if len(w)>1 and w not in
                {'DA','DE','DO','DAS','DOS'}]) < 2 or any(len(w)==1 and w!='E' for w in words[1:])):
            continue
        yield re.sub(r'\D','',token[0]),name


def named_cpfs(raw):
    """Exige confirmação na mesma página para uma inicial separada pelo OCR."""
    parts = re.split(r'<details\b[^>]*>(.*?)</details>',raw,flags=re.I|re.S)
    main = '\n'.join(parts[::2])
    pairs = set(_bindings(main))
    if not pairs:
        return
    alternatives = {pair for part in parts[1::2] for pair in _bindings(part)}
    context = {}
    if len(scan(main)) == 1:
        for field in _PERSON_FIELD.finditer(norm(main)):
            key = field[1].removeprefix('DATA DE ')
            context[key] = ' '.join(field[2].split())
    for number,name in sorted(pairs):
        split = name[1:2]==' '
        if split:
            joined = name[0]+name[2:]
            if (number,joined) not in alternatives:
                continue
            name = joined
        if len(set(number))>1:
            yield number,name,context,split


def compare_names(records, source):
    """Um aviso por par de leituras, sem fundir titulares ou escolher um CPF."""
    groups = {}
    for ref,number,name,context,split in records:
        groups.setdefault(name,{}).setdefault(number,[]).append((ref,context,split))
    conflicts = []
    covered = set()
    for name,values in sorted(groups.items()):
        if len(values)!=2:
            continue
        a,b = sorted(values)
        positions = [i for i in range(11) if a[i]!=b[i]]
        if len(positions)!=1:
            continue
        left,right = values[a],values[b]
        # Se os dois valores já pertencem ao mesmo documento, pode haver homônimos.
        def doc(ref):
            return ref[0],ref[1].partition(' · ZIP ')[2]
        if {doc(r) for r,_,_ in left} & {doc(r) for r,_,_ in right}:
            continue
        fields = {}
        for _,context,_ in left+right:
            for key,value in context.items():
                fields.setdefault(key,set()).add(value)
        if any(len(options)>1 for options in fields.values()):
            continue
        pos = positions[0]
        descriptions = []
        for number,items in ((a,left),(b,right)):
            refs = sorted({r for r,_,_ in items})
            calculation = 'compatíveis' if valid(number) else 'incompatíveis'
            descriptions.append(', '.join(map(source,refs))+f' — algarismo {number[pos]}, dígitos {calculation}')
            covered.update((r,number) for r in refs)
        note = ' Espaçamento do nome conferido em leitura alternativa.' if any(s for _,_,s in left+right) else ''
        conflicts.append(f'- CPF · {name} · diferença no {pos+1}º algarismo. '+
                         '. '.join(descriptions)+'.'+note+' Confira os originais e descarte homônimos. A identidade não foi confirmada.')
    return conflicts,covered
