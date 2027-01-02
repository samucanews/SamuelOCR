"""Contatos e chaves numéricas por página. Não consulta cadastro nem valida titularidade."""
import re

# Códigos nacionais da Anatel. O DDD 61 abrange duas UFs.
UF = {ddd: uf for uf, group in {
    'SP':'11 12 13 14 15 16 17 18 19', 'RJ':'21 22 24', 'ES':'27 28',
    'MG':'31 32 33 34 35 37 38', 'PR':'41 42 43 44 45 46', 'SC':'47 48 49',
    'RS':'51 53 54 55', 'DF/GO':'61', 'GO':'62 64', 'TO':'63', 'MT':'65 66',
    'MS':'67', 'AC':'68', 'RO':'69', 'BA':'71 73 74 75 77', 'SE':'79',
    'PE':'81 87', 'AL':'82', 'PB':'83', 'RN':'84', 'CE':'85 88', 'PI':'86 89',
    'PA':'91 93 94', 'AM':'92 97', 'RR':'95', 'AP':'96', 'MA':'98 99',
}.items() for ddd in group.split()}

CONTACT = re.compile(r'\b(?:TEL(?:EFONE)?|CEL(?:ULAR)?|WHATS(?:APP)?|FONE|CONTATO|ZAP)\b[ .:º°|#*–—-]*$',re.I)
PIX = re.compile(r'\b(?:CHAVE[ \t]+(?:DO[ \t]+)?PIX|PIX(?:[ \t]+CHAVE)?)\b[ .:|#*–—-]*$',re.I)
CPF = re.compile(r'\bC\.?P\.?F\.?(?:/CNPJ)?\b[ .:º°|#*–—-]*$',re.I)
PHONE = re.compile(r'(?<![\w+./])(?:\+55[ \t-]*)?(?:\([0-9]{2}\)|[0-9]{2})[ \t-]*'
                   r'(?:9[ \t]*[0-9]{4}|[2-5][0-9]{3})[ \t-]*[0-9]{4}(?![\w/@-])')
KEY = re.compile(r'(?<![\w+./])(?:[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2}|[0-9]{11})(?![\w/@.-])')
DETAIL = re.compile(r'<details\b[^>]*>(.*?)</details>',re.S|re.I)


def digits(value):
    return re.sub('[^0-9]','',value)


def context(before, previous):
    """Rótulos na mesma linha têm prioridade sobre os da linha anterior."""
    return before if before.strip(' \t|*:-') else previous


def non_fiscal(before,previous):
    prefix=context(before,previous)
    return PIX.search(prefix) or CONTACT.search(prefix) or re.search(r'\+55[ \t-]*$',prefix)


def readings(text):
    phones,keys={},{}
    previous=''
    for line in text.splitlines():
        if len(line)>=10:
            for m in PHONE.finditer(line):
                value=m[0]
                number=digits(value.removeprefix('+55'))
                prefix=context(line[:m.start()],previous)
                if PIX.search(prefix):
                    keys[number]=value
                elif number[:2] in UF and not CPF.search(prefix) and (
                        CONTACT.search(prefix) or value.startswith(('(','+55'))
                        or re.search(r'^[0-9]{2} +9? *[0-9]{4}[ -]',value)):
                    phones[number]='Celular' if len(number)==11 else 'Telefone fixo'
            if 'pix' in line.lower() or 'pix' in previous.lower():
                for m in KEY.finditer(line):
                    if PIX.search(context(line[:m.start()],previous)):
                        keys[digits(m[0])]=m[0]
        if line.strip():
            previous=line.strip()
    return phones,keys


def describe(part, page, names, fiscal):
    """Chaves não devem confirmar a si mesmas. Alternativas só geram ressalvas."""
    if len(part)<10:
        return [],[]
    if not any(c in part for c in ('(', '+55')) and not re.search(
            r'(?i)\b(?:pix|tel|telefone|cel|celular|whats|whatsapp|fone|contato|zap)\b|\b\d{2} +9? *\d{4}[ -]',part):
        return [],[]
    chunks=DETAIL.split(part)
    phones,keys=readings('\n'.join(chunks[::2]))
    if not phones and not keys:
        return [],[]
    contacts,payments=[],[]
    for num,kind in phones.items():
        ddd=num[:2]
        states=' / '.join(names[uf] for uf in UF[ddd].split('/'))
        warning=' · [CONFERIR] Também consta como CPF.' if num in fiscal else ''
        contacts.append(f'- Página {page} · {kind} — ({ddd}) {num[2:-4]}-{num[-4:]} · DDD {ddd} — {states}{warning}')
    conflicts=set()
    if not keys:
        return contacts,[]
    for alternative in chunks[1::2]:
        alt_phones,alt_keys=readings(alternative)
        if alt_keys.keys()-keys.keys():
            conflicts.update(keys)
        if alt_phones.keys()-phones.keys():
            conflicts.update(phones)
    for number,value in keys.items():
        if number in conflicts or (number in phones and number in fiscal):
            note='[CONFERIR] Tipo indeterminado. Há leituras ou identificações conflitantes.'
        elif number in phones:
            note='Tipo provável — '+phones[number]+'. Coincide com o telefone de contato.'
        elif number in fiscal:
            note='Tipo provável — CPF. Coincide com o campo CPF.'
        else:
            note='Tipo indeterminado. Conferir no original.'
        payments.append(f'- Página {page} · Chave Pix — {value} · {note}')
    return contacts,payments
