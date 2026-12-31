"""Conferência local de CNPJ numérico e alfanumérico, sem consulta externa."""
import re
import identificadores_veiculares as auxiliares

WEIGHTS = (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
LABEL = re.compile(r'\bC\.?N\.?P\.?J\.?(?:/CPF)?(?:\s*N[°ºO.]*)?[\s:#|.-]*$', re.I)
TOKEN = re.compile(
    r'(?<![\w/])(?<![0-9][.-])(?:[A-Za-z0-9]{2}\.?[A-Za-z0-9]{3}\.?[A-Za-z0-9]{3}'
    r'/[A-Za-z0-9]{4}-?[0-9]{2}|[A-Za-z0-9]{12}-?[0-9]{2})(?![\w/])'
)


def normalize(value):
    return re.sub(r'[./ \t-]', '', value).upper() if value.isascii() else ''


def valid(value):
    num = normalize(value)
    if not re.fullmatch('[A-Z0-9]{12}[0-9]{2}', num) or len(set(num)) == 1:
        return False
    digits = [ord(c) - 48 for c in num[:12]]
    for weights in (WEIGHTS[1:], WEIGHTS):
        remainder = sum(d * w for d, w in zip(digits, weights)) % 11
        digits.append(0 if remainder < 2 else 11 - remainder)
    return num[-2:] == f'{digits[12]}{digits[13]}'


def scan(text):
    # Reunir partes separadas pelo OCR apenas junto à pontuação.
    text = re.sub(r'(?<=[A-Za-z0-9])\s*([./-])\s*(?=[A-Za-z0-9])', r'\1', text)
    motors = auxiliares.numeric_engines(text)
    found = {}
    for match in TOKEN.finditer(text):
        raw = match[0]
        num = normalize(raw)
        prefix = text[max(0, match.start()-60):match.start()]
        labeled = bool(LABEL.search(prefix))
        if not labeled and raw in motors:
            continue
        if not labeled and re.search(r'\b(?:processo|protocolo)\s*(?:n[º°o.]*)?[\s:#.-]*$', prefix, re.I):
            continue
        if not labeled and '/' not in raw and not num.isdigit():
            continue  # Evitar códigos de rastreio e palavras soltas.
        found[num] = labeled or '/' in raw or found.get(num, False)
    return found


def report(raw):
    rows = []
    for i, page in enumerate(re.split(r'(?m)^## Página \d+[ \t]*$', raw)):
        main = re.sub(r'<details>.*?</details>', '', page, flags=re.S)
        primary = scan(main)
        for num, certain in scan(page).items():
            formatted = f'{num[:2]}.{num[2:5]}.{num[5:8]}/{num[8:12]}-{num[12:]}'
            label = f'**{formatted}**' if certain else f'{num} (possível CNPJ sem rótulo)'
            status = ('Dígitos compatíveis.' if valid(num) else
                      'Dígitos incompatíveis. Confira no original.')
            if num not in primary:
                status += ' Somente na leitura alternativa. Confira no original.'
            rows.append(f'- Página {i or 1} · {label} — {status}')
        if re.search(r'(?<!CPF/)\bCNPJ\b(?!/CPF)',main,re.I) and not primary:
            rows.append(f'- Página {i or 1} · CNPJ sem leitura completa. Confira no original.')
    if not rows:
        return ''
    return ('## Conferência de CNPJ\n\n'+'\n'.join(rows)+
            '\n\n> Cálculo local pelo módulo 11. Não confirma empresa, razão social '
            'ou situação cadastral. Receita Federal não consultada.\n\n')
