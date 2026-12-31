# Placas brasileiras

A etapa 4.4 faz conferência de formato e comparação de leituras. Não calcula dígito verificador nem consulta registros de veículos.

## Formatos e limites

O [Detran-SP](https://operacoes.sp.gov.br/DetranWeb/faces/pages/conteudos/empresasEstampadorasDePlacasPIV/saibaMaisSobreNovoModeloDePlacas.xhtml) descreve os formatos antigo e Mercosul no Brasil. O [Governo do Ceará](https://www.ce.gov.br/seinfra/2020/03/16/esclareca-suas-duvidas-sobre-a-placa-padrao-mercosul/) explica a transição. O aplicativo não converte automaticamente uma placa na outra.

| Exemplo fictício | Leitura |
| --- | --- |
| ABC-0012 | Antiga, três letras e quatro números |
| XYZ0I09 | Mercosul, três letras, um número, uma letra e dois números |
| ABC0012/SP no campo anterior | Placa anterior ABC-0012 e UF SP |

O tipo do documento não define o formato da placa. Uma placa antiga pode aparecer em um CRLV-e. O I na quinta posição pode ser letra. Substituir por 1 sem evidência mudaria o formato e a identificação.

## Como conferir

O [módulo de placas](../../core/placas.py) busca o rótulo e a linha de valores na mesma página de um formulário veicular reconhecido. Agrupa diferenças de separador e caixa, preserva zeros e separa os campos atual e anterior. A UF vem do campo lido. A sigla do órgão emissor não preenche uma UF ausente.

Quando há dúvida e coordenadas suficientes, a releitura usa recortes temporários com contraste ajustado. Uma tentativa de recorte com UF inexistente fica apenas na auditoria. A transcrição inicial permanece disponível. Um campo vazio ou mascarado não autoriza copiar a outra placa. Sem rótulos ou com campos cortados, a extração pode falhar.

A coincidência destaca candidatos repetidos nos dois campos, sem definir qual é o correto. Confira as posições divergentes no original. Consulte os [testes com dados fictícios](../../tests/test_placas.py).
