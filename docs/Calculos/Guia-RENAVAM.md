# RENAVAM — conferência local do dígito

O [comunicado do Denatran](https://www.gov.br/mdr/pt-br/noticias/codigo-do-renavan-ganhara-dois-digitos-a-partir-de-1o-de-abril-de-2013) descreve a ampliação do código de 9 para 11 dígitos e os zeros à esquerda nos registros antigos. Ele não especifica o cálculo. Para os pesos e restos, usamos como referência técnica uma [implementação pública em Python](https://gist.github.com/ellisonleao/9df23e2c57d388ac5a26b96cb50f6634). Não localizamos especificação oficial do algoritmo. O resultado indica compatibilidade matemática, sem consulta ao cadastro ou garantia de autenticidade, leitura ou titularidade.

## Cálculo

1. Preservar a grafia lida. Para calcular, separar o último algarismo do código de 9 ou 11 dígitos. Leituras de 10 dígitos e sequências uniformes ficam inconclusivas.
2. Multiplicar os algarismos da base, da direita para a esquerda, por 2 até 9. Reiniciar em 2 se ainda houver algarismos.
3. Obter o resto da soma dos produtos por 11. Para restos 0 e 1, o dígito esperado é 0. Nos demais casos, subtrair o resto de 11.
4. Comparar o resultado com o algarismo lido. Não substituir o valor por outro.

## Exemplos fictícios

| Leitura | Soma | Resto | DV esperado | Resultado |
| --- | ---: | ---: | ---: | --- |
| `123456789` ou `00123456789` | 156 | 2 | 9 | Compatível |
| `01234567891` | 202 | 4 | 7 | Incompatível |
| `12345678900` | 231 | 0 | 0 | Compatível |
| `12345678960` | 243 | 1 | 0 | Compatível |

## Cruzamento e limites

Buscar o rótulo RENAVAM e números próximos na mesma leitura da página. Separar os blocos de arrecadação reconhecidos e preservar a transcrição. O filtro de CPF atua na ocorrência contextualizada. Uma coluna misturada, um rótulo ausente ou uma leitura truncada podem impedir a associação.

Usar dois zeros adicionais para comparar o formato antigo com o atual. Mostrar fontes e posições no formato de 11 dígitos quando houver dois códigos completos com uma ou duas diferenças na página. Valores muito distintos ou mais de duas opções exigem conferência manual. Entre páginas ou arquivos, destacar apenas repetições exatas de números com DV compatível após normalização. Uma coincidência não vincula proprietários nem prova que os documentos se referem ao mesmo veículo.

Ver [implementação](../../core/renavam.py) e [testes sintéticos](../../tests/test_renavam.py).
