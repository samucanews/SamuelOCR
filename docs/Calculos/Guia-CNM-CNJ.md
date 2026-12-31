# SamuelOCR — Código Nacional de Matrícula de imóveis

Versão 4.0-alpha.7 · Mac e Windows · cálculo local

## Fonte e alcance

O [Código Nacional de Normas do CNJ, Provimento 149/2023, art. 330](https://atos.cnj.jus.br/atos/detalhar/5243) estabelece a composição do CNM. O § 1º trata dos zeros à esquerda e o § 2º indica o Módulo 97 Base 10 da ISO 7064:2003. Consulte também o [texto compilado pelo CNJ, seção III](https://atos.cnj.jus.br/files/compilado140806202506056841a4c617fe6.pdf#page=154). O art. 331 trata da posição do código na ficha.

O cálculo abaixo descreve a implementação do SamuelOCR. O programa não consulta o registro de imóveis. Um resultado compatível não comprova autenticidade, propriedade, vigência, ausência de ônus ou correspondência com o imóvel do contrato.

## Leitura dos campos

Exemplo sintético para teste — `123456.3.0000042-28`.

| Posições | Campo | Exemplo |
|---|---|---|
| 1–6 | CNS da serventia | 123456 |
| 7 | Livro 2 (Registro Geral) ou 3 (Registro Auxiliar) | 3 |
| 8–14 | Número de ordem com sete posições | 0000042 |
| 15–16 | Dígitos verificadores | 28 |

A matrícula local 42 pode aparecer como 0000042 no CNM. Os zeros são preservados na saída. O programa compara o valor numérico apenas para cruzar os dois campos.

## Cálculo reproduzível

1. Retire os separadores e reserve os dois últimos dígitos lidos.
2. Acrescente 00 à base de 14 dígitos. No exemplo, o resultado é `1234563000004200`.
3. Divida por 97 e guarde o resto, que neste caso é 70.
4. Calcule 98 − 70 = 28. Use duas posições, incluindo zero inicial quando necessário.
5. Compare os dígitos calculados com os lidos. Como verificação adicional, o número completo do exemplo deixa resto 1 ao ser dividido por 97.

```python
base = "12345630000042"
calculado = f"{98 - int(base + '00') % 97:02d}"
assert calculado == "28"
assert int(base + calculado) % 97 == 1
```

## Uso em dossiês

- O formato pontuado pode ser identificado sem rótulo. Para sequências compactas ou espaçadas, o programa procura o rótulo CNM ou Código Nacional de Matrícula.
- O programa agrupa códigos iguais e informa o resultado por página. Compara o número e, quando legível, o livro do cabeçalho. Referências a registros anteriores no corpo das averbações não substituem esse cabeçalho.
- O cálculo dos dígitos e a comparação com a ficha são independentes. Um CNM matematicamente correto pode pertencer a outra ficha.
- Em caso de divergência, confira o código inteiro na imagem. Não substitua automaticamente os dois últimos dígitos. Se houver códigos diferentes na página, identifique a ficha correspondente antes de usar os dados.
- Uma página sem cabeçalho comparável pode ter CNM compatível. A ausência de um segundo campo limita apenas a comparação.
- Preserve o PDF original junto ao Markdown. O número isolado da matrícula não basta para executar o cálculo.

## Cabeçalho tabular e escritura

Nas fichas com colunas de matrícula e imóvel, a leitura pode trazer primeiro uma linha de números e depois os rótulos de lote e quadra. Exemplo fictício:

```text
MATRÍCULA   IMÓVEL   Registro anterior
12.345      05       21      99
            LOTE     QUADRA  SEÇÃO
```

O aplicativo compara a primeira coluna com o número local do CNM da mesma página. Uma leitura alternativa é identificada como tal e exige conferência. O número junto a “Registro anterior”, isoladamente, não identifica a matrícula atual.

O consolidado procura uma escritura pública com referência explícita à matrícula, ao número do registro de imóveis e ao município. A ficha deve ter cabeçalho compatível e CNM do livro 2 com dígitos compatíveis. UFs explicitamente diferentes impedem o vínculo. Se houver vários CNMs candidatos, o relatório pede conferência. A coincidência dos campos não comprova que a transmissão foi registrada.

## Código e testes

Consulte [cnm.py](../../core/cnm.py), [review.py](../../core/review.py), [testes.py](../../core/testes.py) e [testes de cruzamento](../../tests/test_cnm.py). Na raiz do repositório, execute `python3 verify.py` em um ambiente com as dependências do projeto. Os testes usam dados sintéticos.
