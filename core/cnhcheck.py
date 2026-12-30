import modelo_cnh
"""Conferência local do registro conforme docs/Calculos/Guia-CNH-CONTRAN.md."""
import re
from quality import cnh, norm


def valid(number):
    if not re.fullmatch(r'[0-9]{11}', number) or len(set(number)) == 1:
        return False
    base = list(map(int, number[:9]))
    first = sum(d * (9 - i) for i, d in enumerate(base)) % 11
    second = sum(d * (i + 1) for i, d in enumerate(base)) % 11
    if first == 10:
        first = 0
        second = (second - 2) % 11
    return number[9:] == f'{first}{second % 10}'


def recognized(text):
    t = norm(text)
    return cnh(t) or bool(modelo_cnh.degraded(t)) or (modelo_cnh.classify(text) or (None,))[0]==modelo_cnh.CURRENT or ('REGISTRO' in t and 'VALIDADE' in t and
                      'HABILITA' in t and 'IDENTIDADE' in t and 'CPF' in t)


# Apenas o campo de registro, nunca uma busca por qualquer número de 11 dígitos.
REG = r'(?:N[°ºO.]?\s*)?REGISTRO\b'
NUM = r'(?P<reg>[0-9]{9}[-. ]?[0-9]{2})(?![\w/])'
CPF = r'[0-9]{3}\.?[0-9]{3}\.?[0-9]{3}-?[0-9]{2}'


def field(line, prev):
    line, prev = norm(line), norm(modelo_cnh.labels(prev))
    direct = re.search(r'\b' + REG + r'(?: DA CNH)?[ :|.-]*' + NUM, line)
    if direct:
        return direct
    if not re.search(r'\b' + REG, prev):
        return None
    if re.search(r'\b4D[ .:-]*CPF.*\b5\b.*REGISTRO',prev):
        return re.match(r'[ |]*'+CPF+r'[ |]+'+NUM,line)
    if 'CPF' in prev and not re.match(r'[ |]*'+CPF+r'[ |]+'+CPF,line):
        return None
    if 'CPF' in prev and prev.index('CPF') < prev.index('REGISTRO'):
        return re.match(r'[ |]*' + CPF + r'[ |]+' + NUM, line)
    if re.search(r'ESPELHO|FORMULARIO|SEGURANCA', prev):
        return None
    return re.match(r'[ |]*' + NUM, line)


def numbers(text):
    prev = ''
    for line in text.splitlines():
        if not line.strip():
            continue
        match = field(line, prev)
        if match:
            yield re.sub(r'\D', '', match['reg'])
        prev = line


# TD1 com número estendido. Não inferir caracteres ausentes nem corrigir O/0.
MRZ = re.compile(r'I<BRA([0-9]{9})<([0-9]{2})([0-9])<{12}')


def mrz_readings(text):
    for line in text.splitlines():
        row = ''.join(line.upper().split())
        if not row.startswith('I<BRA'):
            continue
        match = MRZ.fullmatch(row)
        if not match:
            yield None
            continue
        number = match[1]+match[2]
        check = sum(int(d)*(7,3,1)[i%3] for i,d in enumerate(number)) % 10
        yield number if check == int(match[3]) and valid(number) else None


def mrz_note(page, main, printed):
    model = modelo_cnh.classify(main)
    if not model or model[0]!=modelo_cnh.CURRENT:
        return ''
    readings = set(mrz_readings(page))
    if not readings:
        return ''
    for alt in re.findall(r'<details>.*?</details>',page,re.S):
        other = modelo_cnh.classify(alt)
        if other and other[0]!=modelo_cnh.CURRENT:
            return 'Modelos conflitantes. MRZ desconsiderada. Confira no original.'
    damaged = None in readings
    readings.discard(None)
    if not readings:
        return 'MRZ incompleta ou incompatível com os cálculos. Confira no original.'
    if len(readings)>1 or (printed and set(printed)!=readings):
        return ('Divergência entre leituras de registro. Candidatos da MRZ — '+
                ', '.join(sorted(readings))+'. Confira no original antes de usar.')
    number = next(iter(readings))
    if printed:
        note = 'MRZ coincide com o campo de registro.'
    else:
        note = ('Registro provável **'+number+'** recuperado pela MRZ. '
                'Campo de registro ausente ou ilegível na leitura geral. Confira no original.')
    if number not in set(mrz_readings(main)):
        note += ' MRZ legível somente na leitura alternativa.'
    if damaged:
        note += ' Há também leitura incompleta ou incompatível da MRZ.'
    return note+' Dígito da MRZ e módulo 11 da CNH compatíveis.'


def contextual(main):
    """Hipótese isolada. Nunca promove o candidato a identificador de pessoa."""
    import cpfcheck
    t = norm(main)
    if not modelo_cnh.degraded(t) or re.search(r'\bREGISTRO\b',t):
        return None
    cpfs = re.findall(r'\b\d{3}\.\d{3}\.\d{3}-\d{2}\b',t)
    if len(cpfs)!=1 or not cpfcheck.valid(re.sub(r'\D','',cpfs[0])):
        return None
    candidates = re.findall(r'(?<![\w/])\d{11}(?![\w/])',t)
    if not re.search(r'\b[A-Z]{2}\d{9}\s+#{11}\s+'+modelo_cnh.DATE,t):
        return None
    if len(candidates)!=1 or re.search(r'\b(?:CPF|ESPELHO|SEGURANCA|RENACH|FORMULARIO)\W*'+candidates[0],t):
        return None
    n=candidates[0]
    if valid(n) and not cpfcheck.valid(n):
        return n


def report(raw):
    output = []
    for i, page in enumerate(re.split(r'(?m)^## Página \d+[ \t]*$', raw)):
        main = re.sub(r'<details>.*?</details>', '', page, flags=re.S)
        if not recognized(main):
            continue
        primary = set(numbers(main))
        values = list(dict.fromkeys(numbers(page)))
        prefix = f'- Página {i or 1} · '
        note = mrz_note(page,main,values)
        if note:
            output.append(prefix+note)
        colored = {n for n in re.findall(r'(?m)^Faixa vermelha · ([0-9]{11})$',page) if valid(n)}
        if colored:
            sources = set(values)
            if (modelo_cnh.classify(main) or (None,))[0]==modelo_cnh.CURRENT:
                sources.update(n for n in mrz_readings(page) if n)
            if len(colored | sources)>1:
                status = 'Divergência entre leituras. Não escolha automaticamente.'
            elif sources:
                status = 'Coincide com outra leitura.'
            else:
                status = 'Candidato a registro. A posição do campo não foi confirmada.'
            output.append(prefix+'OCR direcionado da faixa vermelha — '+', '.join(sorted(colored))+
                          '. Módulo 11 compatível. '+status+' Confira no original.')
        candidate = contextual(main) if not values and not colored and not note else None
        if candidate:
            output.append(prefix+'Possível registro **'+candidate+'** pelo contexto. Módulo 11 compatível, sem rótulo legível. Confira no original antes de usar.')
        elif not values and not note.startswith('Registro provável'):
            output.append(prefix+'Registro ausente, incompleto ou ilegível na leitura geral. Confira no original.')
        elif len(values) > 1:
            output.append(prefix+'Registros diferentes ou leituras divergentes. Confira no original.')
        for number in values:
            verdict = ('Dígitos compatíveis pelo módulo 11.' if valid(number) else
                       'Dígitos incompatíveis pelo módulo 11. Confira no original.')
            if number not in primary:
                verdict += ' Somente na leitura alternativa. Confira no original.'
            output.append(prefix+'Registro **'+number+'** — '+verdict)
    if not output:
        return ''
    return ('## Conferência do registro da CNH\n\n'+'\n'.join(output)+
            '\n\n> Cálculo local apenas para o registro, não para o espelho ou código de segurança. '
            'Não confirma autenticidade, titularidade, validade ou situação da habilitação. '
            '[Validação oficial da Senatran](https://www.gov.br/pt-br/servicos/validar-cnh).\n\n')
