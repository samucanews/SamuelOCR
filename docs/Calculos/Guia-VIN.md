# Chassi e VIN

O [módulo de conferência](../../core/vin.py) analisa cada página de formulário veicular reconhecido. Busca um identificador junto a CHASSI, CHASSIS, CHASS ou VIN. Preserva o texto original e os zeros iniciais. Barras de preenchimento ficam na transcrição. Nunca troca O por 0 nem completa caracteres pelo ano esperado.

## Como interpretar

- O perfil de VIN moderno usa 17 posições com dígitos e letras latinas, exceto I, O e Q. O relatório separa WMI (1–3), VDS (4–9) e VIS (10–17). A triagem espera os quatro últimos caracteres numéricos. Veículos antigos ou fora do perfil exigem análise manual. Veja o [manual de Minas Gerais](https://manual.transito.mg.gov.br/regulamento-tecnico-ecvs/dos-sinais-identificadores-na-vistoria-veicular/numero-de-identificacao-veicular-vin) e a [referência do Detran-SE](https://arquivos.detran.se.gov.br/RegulamentoGravacaoChassi.pdf).
- A posição 10 é comparada ao ano-modelo impresso, separado da fabricação e do exercício. A referência brasileira é a [Resolução CONTRAN 968/2022](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/resolucao9682022.pdf/%40%40download/file). O aplicativo limita a comparação ao ciclo 2010–2039, na ordem `ABCDEFGHJKLMNPRSTVWXY123456789`, conforme a [tabela de anos do 49 CFR 565.15](https://www.law.cornell.edu/cfr/text/49/565.15). Sem indicação inequívoca nesse intervalo, o ano fica sem conferência. O código isolado não define a década.
- A posição 9 só é calculada quando o texto principal menciona explicitamente 49 CFR 565 ou 49 CFR Part 565. Essa é uma condição conservadora do aplicativo. Não se presume a regra pelo país de fabricação. Consulte [49 CFR 565.13](https://www.law.cornell.edu/cfr/text/49/565.13) e [565.15](https://www.law.cornell.edu/cfr/text/49/565.15). Cada dígito mantém seu valor. As letras `ABCDEFGHJKLMNPRSTUVWXYZ` correspondem a `12345678123457923456789`. Multiplicam-se as posições pelos pesos `8 7 6 5 4 3 2 10 0 9 8 7 6 5 4 3 2`. O resto da soma por 11 dá o dígito, com X para resto 10.

## Exemplo fictício e limites

Em `0AB12345ZMA000123`, M é compatível com 2021. Se o campo ano-modelo indicar 2020, o relatório aponta divergência. O Z na posição 9 não gera rejeição automática em um CRLV brasileiro.

Se faltar uma leitura principal única e compatível, o aplicativo tenta localizar a linha abaixo de um rótulo único na imagem. Usa dois tratamentos para realçar a tinta e um para suavizar o fundo. Sem coordenadas suficientes, conserva a leitura disponível. Os recortes são temporários. Candidatos compatíveis distintos continuam visíveis e tentativas incompatíveis ficam na auditoria. Confira mesmo um candidato único no original. Não há consulta de cadastro, confirmação de fabricante ou prova de autenticidade.

Os [testes automatizados](../../tests/test_vin.py) cobrem o cabeçalho, a estrutura, os anos, o dígito numérico e X, o conflito entre alternativas e o recorte nos dois relatórios.
