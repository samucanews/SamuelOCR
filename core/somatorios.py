"""Conferência das linhas já agrupadas pelo OCR de uma foto."""
import re

SECTION = 'Conferência de somatórios'
TOTAL = re.compile(r'(?:total(?: geral)?|soma)\b\s*[:=]?\s*(.*)', re.I)
NUMBER = re.compile(r'(?:[0-9]{1,9}|[0-9]{1,3}(?:\.[0-9]{3}){1,2})(?:,[0-9]{2})?')
NAME = r"[^\W\d_]+(?:[ '\-]+[^\W\d_]+){0,5}"
TOKEN = r'[0-9][0-9.,]*'
ID_FIELD = re.compile(r'\b(?:CPF|CNPJ|RENAVAM|CEP|CHASSI|PROTOCOLO|AGÊNCIA|AGENCIA|PLACA)\b', re.I)
RIGHT = re.compile(rf'({NAME})\s*[:=]?\s+({TOKEN})')
LEFT = re.compile(rf'({TOKEN})\s+({NAME})')
# Quando o OCR devolve um número no lugar do nome, exigir colunas distintas.
UNCERTAIN = re.compile(rf'(\d{{1,4}})\s{{2,}}({TOKEN})')


def units(token):
    """Centésimos inteiros, sem inferência de moeda ou arredondamento."""
    if NUMBER.fullmatch(token):
        integer, _, decimal = token.partition(',')
        return 100 * int(integer.replace('.', '')) + int(decimal or '0')


def display(value):
    integer, decimal = divmod(value, 100)
    return format(integer, ',').replace(',', '.') + (f',{decimal:02d}' if decimal else '')


def item(line):
    match = RIGHT.fullmatch(line)
    if match:
        return 'direita', match[1], match[2]
    match = LEFT.fullmatch(line)
    if match and len(match[2]) >= 2:
        return 'esquerda', match[2], match[1]
    match = UNCERTAIN.fullmatch(line)
    if match:
        return 'direita', '', match[2]


def render(text):
    """Um bloco por foto. Não combinar regiões, alternativas ou páginas."""
    lines = [s.strip() for s in text.splitlines() if s.strip()]
    if not 3 <= len(lines) <= 100 or any(len(s) > 100 for s in lines):
        return ''
    if ID_FIELD.search(text) or sum(any(c.isdigit() for c in s) for s in lines) < 2:
        return ''
    entries = []
    totals = []
    for n, line in enumerate(lines):
        total = TOTAL.fullmatch(line)
        if total:
            totals.append((n, total[1]))
        elif row := item(line):
            entries.append((n, *row))
    named = [r for r in entries if r[2]]
    if len(named) < (2 if totals else 3) or len(entries) * 3 < len(lines):
        return ''
    start, end = entries[0][0], entries[-1][0]
    # Um número isolado só pode ser candidato a total imediatamente após as parcelas.
    explicit = bool(totals)
    if not totals and end+1 < len(lines) and re.fullmatch(TOKEN, lines[end+1]):
        totals.append((end+1,lines[end+1]))
    if not totals and len(named) < 4:
        return ''
    reasons = []
    if len(totals) != 1 or totals[0][0] != end+1:
        reasons.append('total ausente ou sem posição única')
    if end-start+1 != len(entries) or len({r[1] for r in entries}) != 1:
        reasons.append('linha incompleta ou coluna ambígua')
    if any(re.search(r'\d', line) for line in lines[:start]):
        reasons.append('números anteriores sem associação segura')
    if any(re.search(r'\?{2,}|rasurad[oa]|ileg[ií]vel', line, re.I) for line in lines[:end+1]):
        reasons.append('possível rasura ou trecho ilegível')
    amounts = [units(r[3]) for r in entries]
    total = totals[0][1] if len(totals) == 1 else ''
    expected = units(total)
    if None in amounts or (len(totals) == 1 and expected is None):
        reasons.append('dígitos ou separadores duvidosos')
    if any(re.search(r'\d{3}|\d[.,]\d|^\d+$', line) for line in lines[end+2:]):
        reasons.append('outros valores após o possível total')
    if sum(not r[2] for r in entries) > 1:
        reasons.append('várias linhas sem identificação')
    if not reasons:
        amount = sum(amounts)
        if amount == expected:
            result = f'Soma compatível — {len(entries)} parcelas somam {display(amount)}.'
        elif explicit:
            result = f'Soma divergente — {len(entries)} parcelas somam {display(amount)} e o total lido é {total}.'
        else:
            reasons.append('último valor sem rótulo e diferente da soma')
    if reasons:
        result = 'Soma inconclusiva — ' + ', '.join(reasons) + '.'
    output = ['## '+SECTION, '', '- '+result]
    if total:
        label = 'Total lido' if explicit else 'Possível total sem rótulo'
        output.append(f'- {label} — {total.replace("|", " ")}')
    output += ['', '| Linha do bloco | Identificação lida | Valor lido |', '| --- | --- | ---: |']
    for n, _, name, token in entries:
        label = name or '[CONFERIR] identificação incerta'
        flag = ' [CONFERIR]' if units(token) is None else ''
        output.append(f'| {n+1} | {label} | {token}{flag} |')
    output += ['', '> Confira nomes, rasuras e valores no original. A soma usa a notação brasileira e não confirma a leitura nem a unidade.']
    return '\n'.join(output)
