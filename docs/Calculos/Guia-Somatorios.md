# Somatórios em listas de fotos

## Fonte e escopo

A regra local vem dos casos do [TA-007.C](../Testes-Aleatorios/TA-007.md).
A fonte de cada parcela é a linha reconhecida na foto pelo motor selecionado.
O [módulo](../../core/somatorios.py) trabalha sobre a leitura principal ou
sobre o bloco da folha principal provável. Não consulta serviços externos.

## Como conferir

1. Identificar texto e número na mesma linha. Exigir pelo menos duas
   identificações com total explícito ou três com total sem rótulo.
   Manter cada ocorrência, mesmo quando nome e valor se repetem.
2. Aceitar inteiros de até nove algarismos, pontos de milhar em grupos de
   três e vírgula com dois decimais. Converter para centésimos inteiros,
   somar sem arredondamento e comparar com o total na linha seguinte.
3. Com rótulo de soma ou total, indicar compatibilidade ou divergência.
   Um valor isolado sem rótulo só permite indicar compatibilidade se a soma
   fechar. Caso contrário, o resultado é inconclusivo.

## Exemplos fictícios

| Parcelas | Última linha | Resultado |
| --- | --- | --- |
| Lia 1.010,10 e Rui 0,20 | Total 1.010,30 | Compatível |
| Lia 2,30 e Rui 4,20 | Soma 8,00 | Divergente, soma calculada de 6,50 |
| Lia 10, linha ilegível e Rui 3 | Total 13 | Inconclusivo |

## Limites

Não inferir moeda, sinal, dígito, nome ou linha faltante. Uma identificação
numérica em coluna separada pode manter o valor da direita na soma com
aviso. Mais de uma identificação assim torna a soma inconclusiva.
Os números das linhas se referem ao bloco sem linhas vazias.
O OCR pode omitir rasuras ou parcelas inteiras. Uma soma que fecha não
comprova a grafia nem a associação a uma pessoa. Listas com mais de 100
linhas ou linhas com mais de 100 caracteres seguem com leitura geral.

Consulte os [testes fictícios](../../tests/test_somatorios.py) de valores
repetidos, separadores, rasuras, documentos de controle e várias páginas.
