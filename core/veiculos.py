"""Classificação por página e contexto de campos veiculares, sem validar códigos."""
import re
from quality import norm

SECTION = 'Documentos veiculares'
PARTIAL = 'Possível fragmento veicular'
CRV = 'CRV (padrão em papel)'
CRLV = 'CRLV (padrão em papel)'
DIGITAL = 'CRLV-e'
ATPV = 'ATPV-e'
RECEIPT = 'Recibo de transferência de veículo'

# Ordem de leitura do OCR, sem usar o nome ou a extensão do arquivo.
_CERT = r'CERTIFICADO DE REGISTRO'
_AUTO = r'D[EO] VEICUL[O0]'
_LICENSE = _CERT+r' E LICENCIAMENTO(?: ANUAL)? '+_AUTO
_TRANSFER = r'AUTORIZACAO PARA TRANSFERENCIA DE PROPRIEDADE '+_AUTO
_TITLES = {
    CRV: _CERT+' '+_AUTO+r'(?: CRV)?|CRV',
    CRLV: _LICENSE+r'(?: CRLV)?|CRLV',
    DIGITAL: _LICENSE+r' (?:(?:DIGITAL|ELETRONICO)(?: CRLV ?E)?|CRLV ?E)|CRLV ?E',
    ATPV: _TRANSFER+r' (?:(?:DIGITAL|ELETRONICA)(?: ATPV ?E)?|ATPV ?E)|ATPV ?E',
    RECEIPT: _TRANSFER+r'(?: ATPV)?|RECIBO DE (?:TRANSFERENCIA|COMPRA E VENDA)(?: DE PROPRIEDADE)?(?: '+_AUTO+r')?|DUT',
}
# A extração horizontal de um formulário em colunas pode anexar o rótulo vizinho.
_NEIGHBOR = (r'(?: (?:CATEGORIA|POTENCIA CILINDRADA|PESO BRUTO TOTAL|CAPACIDADE|'
             r'CARROCERIA|CODIGO RENAVAM|ESPECIE TIPO|MARCA MODELO VERSAO|PLACA|EXERCICIO)){1,4}')
# Siglas laterais podem entrar antes ou depois do título.
_AGENCY = r'(?:DENATRAN|SENATRAN|DETRAN(?: [A-Z]{2})?)'
_HEADERS = {
    kind: re.compile(r'^(?:'+_AGENCY+' )?(?:'+pattern.replace(' ',r'\s')+')'+
                     ('(?:'+_NEIGHBOR+')?' if kind==DIGITAL else '')+'(?: '+_AGENCY+')?$',re.M)
    for kind,pattern in _TITLES.items()
}
_FIELDS = {
    'RENAVAM': r'(?:CODIGO )?RENAVAM',
    'placa': r'PLACA(?: ATUAL| ANTERIOR)?',
    'chassi': r'CHASS(?:IS?)?|VIN',
    'marca/modelo': r'MARCA (?:MODELO|MOD)',
    'ano de fabricação': r'ANO (?:DE )?FABRICACAO',
    'exercício': r'EXERCICIO',
    'proprietário': r'PROPRIETARIO',
    'comprador': r'COMPRADOR|ADQUIRENTE',
    'vendedor': r'VENDEDOR|ALIENANTE',
    'valor da venda': r'VALOR (?:DA VENDA|DECLARADO|R)',
    'número da ATPV': r'(?:NUMERO|N|NO) (?:DA )?ATPV',
}
_LABELS = {name: re.compile(r'\b(?:'+pattern+r')\b') for name,pattern in _FIELDS.items()}
_IDS = {'RENAVAM','placa','chassi'}


# Restringir o reconhecimento a um rótulo veicular explícito. Nunca expor
# o valor no resumo nem completar um campo ilegível.
SECURITY_LABEL = re.compile(
    r'\bC[ÓO]D(?:IGO)?[ .]*(?:DE[ ]+)?SEG(?:URAN[ÇC]A)?[ .]*(?:D[OA][ ]+)?'
    r'(?P<kind>CRLV(?:[ -]?E)?|CLA|CRV)\b',re.I)
_SECURITY = re.compile(SECURITY_LABEL.pattern+
    r'[ \t:|.=-]*'
    r'(?:(?:(?:CAT|LOCAL|DATA|UF)\b[ \t.|]*){0,4}\r?\n[ \t|]*)?'
    r'(?P<code>[0-9]{11})(?![\w/])',re.I)


def security_codes(text):
    return _SECURITY.finditer(text)


def classify(raw):
    """Devolve o modelo provável e as evidências da transcrição principal."""
    parts = re.split(r'<details\b[^>]*>(.*?)</details>', raw, flags=re.I|re.S)
    result = _reading('\n'.join(parts[::2]))
    if result:
        for alternative in parts[1::2]:
            other = _reading(alternative)
            if other and PARTIAL not in (result[0],other[0]) and other[0] != result[0]:
                return None
    return result


def recover_margin(main, alternatives):
    """Recuperar só linhas impressas do cabeçalho, sem completar dados pessoais."""
    lines = main.splitlines()
    if not lines or 'TRANSFERENCIA DE PROPRIEDADE' not in norm(lines[0]):
        return None
    def key(line):
        return ' '.join(re.findall('[A-Z0-9]+', norm(line)))
    short = key(lines[0])
    if len(short) < 30 or _HEADERS[RECEIPT].fullmatch(short):
        return None
    choices = []
    for engine, text in alternatives:
        rows = text.strip().splitlines()
        if not rows:
            continue
        title = key(rows[0])
        if not (title.endswith(short) and _HEADERS[RECEIPT].fullmatch(title)):
            other = classify(text)
            if other and other[0] not in (PARTIAL, RECEIPT):
                return None
            continue
        model = classify(text)
        if not model or model[0] != RECEIPT:
            continue
        restored = lines.copy()
        restored[0] = rows[0]
        for i in range(1, min(3, len(lines), len(rows))):
            full, tail = key(rows[i]), key(lines[i])
            if (len(tail) >= 20 and full.endswith(tail) and len(full) > len(tail)
                    and full.startswith(('AUTORIZO O DEPARTAMENTO ', 'TRANSFERIR O REGISTRO '))
                    and not re.search(r'\d', rows[i])):
                restored[i] = rows[i]
        result = '\n'.join(restored)
        model = classify(result)
        if model and model[0] == RECEIPT:
            choices.append((result, engine))
    if len({key(result.splitlines()[0]) for result, _ in choices}) == 1:
        return choices[0]


def _fragment(lines):
    # Evitar promover listas, narrativas, formulários conflitantes ou uma
    # placa solta. Usar apenas a leitura principal da própria página.
    text = '\n'.join(lines)
    if re.search(r'\b(?:CRLV|CRV|CERTIFICADO|ATPV|MULTA|NOTIFICACAO|INFRACAO|CONTRATO|APRESENTAR)\b',text):
        return None
    if not re.search(r'\b(?:PLACA|CHASSIS?|RENAVAM)\b',text):
        return None
    for start,line in enumerate(lines):
        if not any(_LABELS[k].search(line) for k in _IDS):
            continue
        block = lines[start:start+24]
        rows = [{k for k,p in _LABELS.items() if p.search(line)}
                for line in block if len(line)<=110]
        ids = set().union(*rows) & _IDS
        if len(ids)<2 or sum(bool(row & _IDS) for row in rows)<2:
            continue
        local = '\n'.join(block)
        if not re.search(r'\b(?:ANO (?:FAB|MOD)\w*|CPF CNPJ|PLACA ANT\w*|ESPECIE TIPO|EXERCICIO)\b',local):
            continue
        if not re.search(r'\b(?:[A-Z]{3} ?\d[A-Z0-9]\d{2}|\d{9,11}|[A-Z0-9]{17})\b',local):
            continue
        found = set().union(*rows)
        return PARTIAL,[k for k in _FIELDS if k in found]


def _reading(main):
    lines = [re.sub('[^A-Z0-9]+',' ',norm(line)).strip() for line in main.splitlines()]
    lines = [line for line in lines if line]
    header = '\n'.join(lines[:16])
    hits = [(kind,m) for kind,pattern in _HEADERS.items() for m in pattern.finditer(header)]
    # Um título digital pode ocupar duas linhas e conter o título antigo completo.
    hits = [(kind,m) for kind,m in hits if not any(
        other.start() <= m.start() and other.end() > m.end() for _,other in hits)]
    if not hits:
        return _fragment(lines)
    if len({kind for kind,_ in hits})!=1:
        return None
    kind,match = hits[0]
    start = header.count('\n',0,match.end())+1
    block = lines[start:start+45]
    # Uma frase enumerando documentos ou campos não basta para identificar uma ficha.
    rows = [{key for key,pattern in _LABELS.items() if pattern.search(line)}
            for line in block if len(line)<=150]
    if sum(bool(row) for row in rows)<2:
        return None
    labels = set().union(*rows)
    ids = labels & _IDS
    if kind in (ATPV,RECEIPT):
        if not {'comprador','vendedor'} <= labels:
            return None
        if not ids and not ('VEICULO' in match[0] and 'valor da venda' in labels):
            return None
        if kind==RECEIPT and 'número da ATPV' in labels:
            return None
    else:
        attributes = labels & {'marca/modelo','ano de fabricação','exercício','proprietário'}
        if len(ids)<2 or not (attributes or len(ids)==3):
            return None
        if kind in (CRV,CRLV) and re.search(r'\b(?:ASSINADO DIGITALMENTE|VALIDAR QR CODE)\b',' '.join(block)):
            return None
        if kind==CRLV and 'exercício' not in labels:
            return None
        if kind==CRV and 'exercício' in labels:
            return None
    fields = [name for name in _FIELDS if name in labels]
    for match in security_codes(main):
        document = match['kind'].upper().replace(' ','').replace('-','')
        title = 'código de segurança do '+('CRLV-e' if document=='CRLVE' else document)
        if title not in fields:
            fields.append(title)
    return kind,fields


def row(raw, location):
    result = classify(raw)
    if result:
        kind, fields = result
        if kind==PARTIAL:
            missing = sorted(_IDS-set(fields))
            note = ' Rótulos ausentes — '+', '.join(missing)+'.' if missing else ''
            return (f'- {location} · [CONFERIR] {PARTIAL}. Título não identificado. '
                    'Modelo indeterminado. Rótulos encontrados — '+', '.join(fields)+'.'+note)
        return f'- {location} · Modelo provável — {kind}. Rótulos encontrados — '+', '.join(fields)+'.'


def report(raw):
    parts = re.split(r'(?m)^## Página (\d+) *$',raw)
    pages = zip(parts[1::2],parts[2::2]) if len(parts)>1 else [('1',raw)]
    rows = [entry for page,body in pages if (entry:=row(body,'Página '+page))]
    if not rows:
        return ''
    return '## '+SECTION+'\n\n'+'\n'.join(rows)+'\n\n'
