"""Conferência local do registro conforme docs/Guia-CNH-CONTRAN.md."""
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
    return cnh(t) or ('REGISTRO' in t and 'VALIDADE' in t and
                      'HABILITA' in t and 'IDENTIDADE' in t and 'CPF' in t)


# Apenas o campo de registro, nunca uma busca por qualquer número de 11 dígitos.
REG = r'(?:N[°ºO.]?\s*)?REGISTRO\b'
NUM = r'(?P<reg>[0-9]{9}[-. ]?[0-9]{2})(?![\w/])'
CPF = r'[0-9]{3}\.?[0-9]{3}\.?[0-9]{3}-?[0-9]{2}'


def field(line, prev):
    line, prev = norm(line), norm(prev)
    direct = re.search(r'\b' + REG + r'(?: DA CNH)?[ :|.-]*' + NUM, line)
    if direct:
        return direct
    if not re.search(r'\b' + REG, prev):
        return None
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


def report(raw):
    output = []
    for i, page in enumerate(re.split(r'(?m)^## Página \d+[ \t]*$', raw)):
        main = re.sub(r'<details>.*?</details>', '', page, flags=re.S)
        if not recognized(main):
            continue
        primary = set(numbers(main))
        values = list(dict.fromkeys(numbers(page)))
        prefix = f'- Página {i or 1} · '
        if not values:
            output.append(prefix+'Registro ausente, incompleto ou ilegível. Confira no original.')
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
