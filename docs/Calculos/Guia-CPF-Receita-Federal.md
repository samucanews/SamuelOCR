# CPF — cálculo dos dígitos verificadores e conferência no SamuelOCR

O CPF tem 11 algarismos. Os nove primeiros formam a base e os dois últimos são dígitos verificadores. Guarde o número como texto para preservar zeros à esquerda.

## 1. Como conferir uma leitura

1. Identifique o rótulo e o titular antes de associar o número a uma pessoa. Uma sequência isolada de 11 algarismos também pode ser um telefone ou registro de CNH.
2. Remova apenas os separadores previstos. Não troque letras por algarismos nem complete um dígito ausente.
3. Exija 11 algarismos de 0 a 9 e rejeite sequências com todos os algarismos iguais.
4. Calcule os dois verificadores. Se houver divergência, mantenha a leitura original e peça conferência. Não substitua os dígitos pelo resultado do cálculo.

## 2. Módulo 11

| Etapa | Entrada | Pesos da esquerda para a direita |
|---|---|---|
| Primeiro verificador | Nove algarismos da base | 10, 9, 8, 7, 6, 5, 4, 3, 2 |
| Segundo verificador | Base seguida do primeiro verificador calculado | 11, 10, 9, 8, 7, 6, 5, 4, 3, 2 |

Multiplique cada algarismo por seu peso e some os produtos. Divida a soma por 11 e use o resto. Se o resto for 0 ou 1, o verificador é 0. Nos demais casos, subtraia o resto de 11.

### Exemplo didático

Para a base `529982247`, sem associação a um titular, o cálculo é o seguinte.

| Etapa | Soma dos produtos | Resto | Verificador |
|---|---|---|---|
| Primeiro | 5×10 + 2×9 + 9×8 + 9×7 + 8×6 + 2×5 + 2×4 + 4×3 + 7×2 = 295 | 9 | 2 |
| Segundo | 5×11 + 2×10 + 9×9 + 9×8 + 8×7 + 2×6 + 2×5 + 4×4 + 7×3 + 2×2 = 347 | 6 | 5 |

O par calculado é `25`. Assim, `529.982.247-25` passa na conferência matemática e `529.982.247-24` falha. Isso não comprova que a leitura pertença à pessoa indicada.

## 3. Nono algarismo e região fiscal

Segundo a Receita Federal, o nono algarismo indica a região fiscal do endereço informado na inscrição inicial. Ele fica imediatamente antes do par de verificadores.

| Algarismo | Região fiscal | Unidades da Federação |
|---|---|---|
| 0 | 10ª | RS |
| 1 | 1ª | DF, GO, MT, MS, TO |
| 2 | 2ª | AC, AM, AP, PA, RO, RR |
| 3 | 3ª | CE, MA, PI |
| 4 | 4ª | AL, PB, PE, RN |
| 5 | 5ª | BA, SE |
| 6 | 6ª | MG |
| 7 | 7ª | ES, RJ |
| 8 | 8ª | SP |
| 9 | 9ª | PR, SC |

Uma CNH emitida em Minas Gerais pode apresentar CPF com nono dígito diferente de 6. A região fiscal não determina naturalidade, residência atual ou local de emissão do documento. Uma diferença de UF, por si só, não invalida o CPF.

## 4. Implementação de referência em Python

~~~python
import re

def validar_cpf(texto: str) -> bool:
    texto = texto.strip()
    if not re.fullmatch(r'[0-9]{11}|[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2}', texto):
        return False
    numero = texto.replace('.', '').replace('-', '')
    if len(set(numero)) == 1:
        return False
    base = [int(c) for c in numero[:9]]
    for peso in (10, 11):
        soma = sum(d * (peso - i) for i, d in enumerate(base))
        resto = soma % 11
        base.append(0 if resto < 2 else 11 - resto)
    return numero[-2:] == f'{base[9]}{base[10]}'

assert validar_cpf('529.982.247-25')
assert not validar_cpf('52998224724')
assert not validar_cpf('00000000000')
~~~

### Telefones e Pix

Antes do cálculo, [contatos.py](../../core/contatos.py) usa rótulos, formatação telefônica e DDD. A tabela local segue os [códigos nacionais por UF da Anatel](https://www.anatel.gov.br/Portal/verificaDocumentos/documento.asp?documentoPath=telefonia_fixa%2Fstfc%2Fcod_prestadoras%2Flista_csp_codigos_nacionais.pdf&numeroPublicacao=141766#page=2). O DDD 61 pode corresponder ao DF ou a Goiás. Para a triagem, são considerados fixos de oito dígitos com início de 2 a 5 e celulares de nove dígitos iniciados em 9. Ver o [regulamento de numeração da Anatel](https://informacoes.anatel.gov.br/legislacao/resolucoes/2025/2022-resolucao-777/).

Exemplo fictício — um contato `(31) 90000-0001` e uma chave Pix `31900000001` na mesma página indicam provável chave de celular. Separadores e o prefixo explícito `+55` são descartados na comparação. Sem evidência adicional, uma chave numérica fica indeterminada, mesmo se seus dígitos forem matematicamente compatíveis com CPF. Um campo CPF explícito é analisado separadamente. Não há consulta à operadora ou ao cadastro Pix. Os [testes sintéticos](../../tests/test_contatos.py) cobrem conflitos e separação de fontes.

O SamuelOCR separa a extração do cálculo em [core/cpfcheck.py](../../core/cpfcheck.py). A função `scan` procura candidatos no texto e a função `valid` recebe apenas algarismos. A consulta cadastral é externa e não é executada pelo aplicativo.

## 5. Fontes e consulta oficial

- [Receita Federal — folheto sobre o CPF e as regiões fiscais](https://www.gov.br/receitafederal/pt-br/assuntos/educacao-fiscal/educacao-fiscal/publicacoes/folhetos/cpf.pdf)
- [Receita Federal — Meu CPF](https://www.gov.br/receitafederal/pt-br/assuntos/meu-cpf)
- [Gov.br — consultar o Cadastro de Pessoas Físicas](https://www.gov.br/pt-br/servicos/consultar-cadastro-de-pessoas-fisicas)

A conferência local não comprova existência, regularidade cadastral, autenticidade do documento ou identidade do titular. Evite compartilhar o CPF completo quando bastar indicar o resultado da conferência.
