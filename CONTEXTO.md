# SamuelOCR — continuidade entre conversas e computadores

Referência inicial em 30/12/2026, após a Rodada 3. Este arquivo explica decisões
que devem sobreviver à troca de conversa. Confira [STATUS.md](STATUS.md) para
saber onde retomar e [Melhorias futuras](docs/Melhorias-Futuras.md) para ver
o checklist atualizado. Se o código avançou, confira o Git antes de planejar.

## Como o aplicativo é usado

O usuário seleciona fotos, PDFs ou capturas no Finder ou no Explorador.
O Markdown precisa permitir que qualquer IA extraia dados para um contrato,
preencha uma ficha ou analise eventos mesmo quando recebe somente o texto.
O processamento deve funcionar localmente. A pessoa confere no original
os campos necessários que ficaram duvidosos e informa apenas as correções.

- Preservar as ações individuais, a cópia de texto e o Markdown Inteligente.
  No lote, manter os individuais e o consolidado. Reaproveitar a leitura.
- Sugerir nomes nos níveis Discreto, Descritivo e Detalhado com a leitura já
  disponível. A prévia do lote reúne individuais, consolidado e pasta com
  data e hora. Não deduzir que itens do mesmo lote são do mesmo imóvel.
- A escolha de GPS da foto é independente da nomenclatura. O texto e o nome
  podem conter dados pessoais. Cópias e renomeações de originais pertencem à
  ação separada de organização, com prévia e confirmação.
- Reconhecer padrões por evidência. Um documento desconhecido continua
  recebendo a leitura geral. Em fichas reconhecidas, facilitar a transcrição
  na ordem de preenchimento, sem inventar valores ou exigir validação extra.
- Evitar dependência de um modelo de IA, de um cartório ou de uma amostra.
  Manter regras comuns no núcleo e testar diferenças entre Vision e Tesseract.

## Decisões de leitura e cruzamento

1. Identificar primeiro o campo pelo rótulo, posição e modelo. Conferir o
   cálculo depois. Uma sequência pode passar em dois cálculos por coincidência.
   Preservar zeros, valor original, alternativas relevantes e origem.
2. Procurar CPF também em documentos genéricos. A região fiscal é apenas
   contexto. UF de emissão diferente não invalida o CPF. Manter fontes e
   limites das regras no [índice de cálculos](docs/Calculos/README.md).
3. Na CNH, distinguir registro, CPF, lateral e rodapé por geração. Separar
   categoria das observações. Se ilegíveis, pedir conferência uma vez.
   Ausência de leitura não permite concluir ausência de restrição ou EAR.
4. Separar divergência de OCR, consistência matemática e vencimento da via.
   Se duas datas possíveis já passaram, indicar vencimento na data de referência
   e manter a divergência. Nunca fabricar validade a partir da emissão.
5. No consolidado, organizar por pessoa e entidade. Vínculos exigem evidência
   identificável. Sobrenome comum, sozinho, não comprova parentesco.
   Preservar regime de bens e nomes anteriores quando documentados.
   Conferir se o contador de divergências bate com os campos apresentados.
6. Distinguir data do ato, registro, emissão e averbação. Comparar várias vias
   sem apagar o histórico. Não presumir limite de 90 dias. Comparar o nome
   do arquivo com a data pertinente e avisar sem renomear o original.
7. Em capturas, preservar a associação entre linha, domínio e horário.
   Distinguir sobreposição de prints de eventos legítimos repetidos.

Ver o [padrão do consolidado](docs/Padrao-Markdown-Inteligente.md).

## Escopo da Rodada 4

A ordem entre frentes fica em [STATUS.md](STATUS.md). A Rodada 4 começa pela classificação de documentos veiculares. Quando o
usuário pedir a etapa 4.1, limitar a mudança ao reconhecimento e à leitura
genérica em caso de dúvida. Testar CRV antigo com impressão fraca, CRLV,
CRLV-e, ATPV-e e recibo. Incluir um documento genérico que mencione uma
placa para detectar falso positivo. Conferir resultados individuais e em lote.

As etapas seguintes cobrem RENAVAM, chassi, placas, identificadores auxiliares,
fotos difíceis, cruzamento e regressão, nessa ordem. Pesquisar fontes antes
de ativar cálculos. JSON opcional e instalação independente de Homebrew
e Python permanecem no planejamento, sem bloquear a rodada.

## Antes de encerrar uma etapa

- Usar dados fictícios no Git. As imagens de conversas anteriores podem não
  estar disponíveis na nova sessão. Distinguir teste automatizado, inspeção
  visual e teste real do OCR. Registrar o que ficou sem teste.
- Regressão sugerida: CNHs de gerações distintas, duas na mesma página,
  foto inclinada, certidões em várias vias, documentos mistos e quatro
  capturas com sobreposição. Medir erros sem alerta e alertas indevidos.
- Seguir [Desenvolvimento](DESENVOLVIMENTO.md). Entregar comandos prontos
  para zsh e permitir teste local antes da publicação. Diferenciar commit,
  envio ao GitHub e criação de pré-release.
- Atualizar STATUS.md com etapa, resultado, pendências e próxima ação.
  Alterar este contexto apenas quando mudar uma decisão duradoura.
