# SamuelOCR — ponto de retomada

## Ordem recomendada

1. **GIT-02** — revisar e enviar manualmente as Alphas 47 a 50, confirmar o commit remoto e os testes do mesmo commit. Envio ainda não conferido.
2. **TA-020.1 e TA-005.B.4** — conferir visualmente os nomes das contas de energia e a prévia da organização no Finder. Repetir no Explorador quando disponível.
3. **BH.1** — comparar os índices de IPTU nos dois Markdown, preservando zeros, letras, final X, emissor e leituras incertas. A pesquisa do dígito fica em BH.5.

**Alpha 50 · [TA-020](docs/Testes-Aleatorios/TA-020.md)** instalada no M1. Os 58 módulos Python conferem com o repositório. Nova execução local dos 349 testes e verificação dos ZIPs aprovadas, sem MSIX. Duas cópias com nomes neutros e quatro páginas, 14,66 s de conversão com Vision e 0,95 ms de mediana no planejamento dos nomes individuais por lote. Três níveis, consolidado, pasta e organização conferidos por script. Tesseract isolado apresentou divergências. Passaram 349 testes e a verificação dos dois ZIPs sem MSIX. Próximo passo em TA-020.1 e TA-005.B.4, conferir a interface instalada.

**Alpha 49 · TA-005.B.5** implementada e testada localmente, sem instalação ou publicação. Criar cópias é a primeira opção e só há aviso final em caso de falha. Passaram 343 testes. Sete entradas com diálogos simulados confirmaram o encerramento silencioso e o aviso único de erro. Pacote do Mac testado com três PNGs fictícios e duas conversões. Ambos os ZIPs verificados sem MSIX. Próximo passo em TA-005.B.4, conferir visualmente no Finder e no Explorador.

**Alpha 48 · TA-005.B.3** implementada e testada localmente, sem publicação. Passaram 342 testes e a verificação dos dois ZIPs, sem MSIX. No pacote do Mac com diálogos simulados, três PNGs fictícios (uma duplicata) geraram três cópias e um consolidado em 2,10 s, com duas conversões e originais intactos. A ação de cópia reúne os arquivos renomeados e um único Markdown Inteligente na nova pasta. A instalação anterior permanece na Alpha 47. Próximo passo em TA-005.B.4, validar a instalação e a interface no Finder e no Explorador antes de retomar BH.1.

**MAC-01 · 02/01/2027.** Registro de serviços conferido no M1 após retirar a ação externa de envio. As quatro ações do SamuelOCR permanecem registradas. Essa preferência é local a cada Mac e independe da versão do aplicativo.

**Git manual em todas as conversas.** O usuário faz o envio e confere o GitHub Actions com os comandos fornecidos conforme [AGENTS.md](AGENTS.md). O commit `ca42fda` chegou à main. Na consulta de 02/01/2027, a [execução 19](https://github.com/samucanews/SamuelOCR/actions/runs/53308439500) passou no Windows e aguardava uma máquina macOS. Conferir o resultado final antes de distribuir os pacotes.

**02/01/2027 · Alpha 47 instalada e conferida no M1.** [TA-019](docs/Testes-Aleatorios/TA-019.md) separa contatos e chaves Pix da conferência de CPF. Nota conferida nas duas saídas, sem novo OCR para a classificação e com transcrição preservada. Diferença de cerca de 5 ms a mais nas medianas finais por conversão. 337 testes passaram, ZIPs conferidos sem MSIX. Sem envio ao GitHub.

**TA-019.1 — Pós-instalação.** 58 componentes e quatro ações conferem. Seis execuções por modo com a nota, medianas de 0,906 s no individual e 0,950 s no Inteligente. Próximo passo em BH.1. Permanecem pendentes a interface do Finder e o Windows.

**02/01/2027 · Alpha 46 instalada e conferida no M1.** Fechamento da etapa de OCR, nomenclatura e organização na `main`, sem nova release. A [sequência de entregas](docs/Melhorias-Futuras.md#qualidade-e-cobertura) e o [histórico](CHANGELOG.md) detalham as versões intermediárias.

- [TA-017](docs/Testes-Aleatorios/TA-017.md) · 329 testes automatizados e verificação local dos ZIPs macOS e Windows, sem MSIX. Dois lotes testados nos três níveis com prévia simulada.
- [TA-018](docs/Testes-Aleatorios/TA-018.md) · No Finder, 11 individuais, dois consolidados e duas pastas com os nomes detalhados esperados. Os avisos de leitura e as divergências precisam de conferência nos originais.
- A mediana para planejar os três níveis ficou abaixo de 4 ms por lote. A conversão completa foi mais lenta nas medições do pacote. A rodada instalada não registrou duração total.

**Próxima frente — BH.1.** Retomar os índices cadastrais de Belo Horizonte com variações de formato e controles de outras cidades. Manter as medições do Finder e a validação visual das duas plataformas no [planejamento](docs/Melhorias-Futuras.md).

## Histórico das verificações anteriores

**Alpha 30 instalada no M1.** TA-008.3 verificada por script. Os casos de matrícula seguida de ficha motivaram a Alpha 31.

**Alpha 29 implementada e testada no pacote local do M1, sem publicação.** [TA-005.C.3](docs/Testes-Aleatorios/TA-005.md) e [TA-008](docs/Testes-Aleatorios/TA-008.md). Três PDFs nos três níveis, Markdown individual e Inteligente, auditoria intacta e cópias conferidas. 228 testes e verificação dos dois ZIPs sem MSIX.

**TA-008.1 — Alpha 29 instalada no M1.** Três níveis conferidos por script, média de 19,55 s por lote. Acentuação parcial. Os casos residuais motivaram TA-008.2. Diálogos visuais e Windows pendentes.

**Alpha 28 implementada e testada no pacote local do M1, sem publicação.** [TA-005.C](docs/Testes-Aleatorios/TA-005.md) padroniza áreas em m² e diferencia os três níveis de nomenclatura das matrículas. Quinze áreas, leitura bruta preservada e três títulos conferidos. Média de 5,86 s contra 5,85 s na Alpha 27, sem chamadas adicionais. Passaram 224 testes e a verificação dos ZIPs sem MSIX.

**TA-005.C.1 — Alpha 28 instalada no M1 e validada por script.** Três níveis, cópias, 15 áreas, duas somas e Inteligente conferidos. Média individual de 5,82 s. Diálogos do Finder e Windows ainda sem validação manual. A acentuação foi incorporada na Alpha 29.

**Alpha 27 instalada e testada pelos scripts no M1, sem publicação.** [TA-005.B](docs/Testes-Aleatorios/TA-005.md) acrescenta a ação Organizar arquivos com SamuelOCR. No pacote anterior à instalação, cópias de dez fotos em 55,74 s. Renomeação e desfazer em duplicatas isoladas com conteúdo preservado. Inteligente em 55,76 s, onze saídas iguais salvo a versão. Passaram 215 testes e a verificação dos ZIPs sem MSIX.

**TA-005.B.1 — Pós-instalação.** Os 50 componentes e as quatro ações conferem. Cópias em 56,34 s. Dez renomeações e reversões em duplicatas, sem alterações nos originais. Inteligente em 55,32 s, onze arquivos iguais às referências da Alpha 26 salvo a versão. Passaram 27 testes dos módulos instalados.

**TA-005.B.1.** Conferir visualmente a prévia, edição, retirada e cancelamento no Finder. Windows pendente (TA-005.B.2). Índices de BH depois da validação.

**Histórico da Alpha 26 no M1.** [TA-005.A](docs/Testes-Aleatorios/TA-005.md) usa o texto disponível para sugerir nomes. Dez fotos no Inteligente em 56,19 s contra 56,75 s na Alpha 25, sem tempo de decisão humana. Dez transcrições preservadas, salvo o rodapé. Prévia discreta calculada em 4,25 ms.

**TA-005.A.1 — Pós-instalação.** 49 componentes e três ações conferem. Dez fotos em 56,84 s no individual e 56,95 s no Inteligente. Quatro opções testadas com escolhas simuladas. Os onze Markdown por conteúdo coincidiram com as referências.

**TA-005.A.1.** Falta conferir visualmente a prévia e o cancelamento no Finder. Windows pendente (TA-005.A.2 e TA-007.C.2).

**Histórico da Alpha 25 no M1.** [TA-007.C](docs/Testes-Aleatorios/TA-007.md) confere listas no Markdown individual e no Inteligente. Oito fotos sem falhas, uma soma compatível com identificação a conferir, uma inconclusiva e seis controles sem somatórios. Mesmas 84 chamadas de OCR por lote da Alpha 24.

**Pós-instalação — TA-007.C.1.** Os 48 componentes e as três ações conferem. Oito fotos em 54,89 s na conversão individual e 50,53 s no Inteligente. Com a lista de presença e a carta, o Inteligente reproduziu os 11 Markdown em 56,02 s. A lista de presença tem uma divergência de data entre motores.

Na [sequência planejada](docs/Melhorias-Futuras.md#qualidade-e-cobertura), a Alpha 26 trata dos nomes dos Markdown (TA-005.A) e a 27 da organização opcional dos originais (TA-005.B). Índices de BH depois.

**Histórico da Alpha 24 no M1.** [TA-006.1 e TA-006.2](docs/Testes-Aleatorios/TA-006.md) recuperaram o cabeçalho da autorização e uma alternativa para a placa do CRV. O CRLV manteve a placa com alerta de releitura inconclusiva. Duas rodadas por versão no M1, sete fotos por lote. Média de 46,19 s contra 45,87 s na Alpha 23 (+0,68%). Passaram 175 testes, `verify.py`, os dois ZIPs sem MSIX e a sintaxe do instalador.

**Pós-instalação — TA-006.4.** Os 47 componentes e as três ações conferem. Sete fotos em 45,38 s na conversão individual e 46,08 s no Inteligente. Os nove Markdown do lote com o bilhete extra foram reproduzidos byte por byte em 49,81 s. Cinco pendências veiculares. Windows pendente.

**Distribuição — [DIST-01 e DIST-02](docs/Melhorias-Futuras.md#distribuição).** Manter 3.12 no Finder. No M1, a Alpha 24 gerou Markdown idêntico em cinco arquivos fictícios. O 3.14.11 economizou 0,047 s por lote em média (0,58%), dentro da variação das rodadas. Antes de migrar, ampliar a amostra com fotos difíceis e validar no Windows. Retomar o 3.15 quando houver ONNX Runtime compatível. A prioridade da Alpha 24 permanece.

**Desempenho — [PERF-01 a PERF-04](docs/Melhorias-Futuras.md#desempenho-do-ocr).** Decisão de manter Python 3.12. Primeira [medição por etapa](docs/Testes-Aleatorios/TA-006.md) na Alpha 24 instalada. Repetir e medir memória simultânea antes de alterar o OCR. Depois, testar reaproveitamento de cálculos e envio em memória, seguido de paralelismo limitado. Avaliar auxiliar Vision persistente somente se a inicialização for relevante. Propostas sem alteração do pacote ou da ordem das Alphas.

### Até a Alpha 23

**Histórico da Alpha 23 no M1.** [TA-007.B](docs/Testes-Aleatorios/TA-007.md) e [TA-006.3](docs/Testes-Aleatorios/TA-006.md) separam blocos conforme a posição do texto. Sete fotos no M1 em 45,22 s contra 45,36 s na Alpha 22, 74 chamadas em cada lote. Passaram 167 testes, `verify.py`, verificação dos ZIPs sem MSIX e sintaxe do instalador.

**Pós-instalação — TA-007.B.1 e TA-006.3.1.** Os 47 componentes e as três ações conferem. Sete individuais idênticos entre ações. Lote inteligente em 45,84 s e individuais em 46,27 s. Três pendências no consolidado. Windows pendente.

**Histórico da Alpha 22 no M1.** No [TA-007.A](docs/Testes-Aleatorios/TA-007.md), o Vision passou a ser a leitura principal dos cálculos. Outras três transcrições preservadas. Mediana do lote de 30,229 s contra 30,341 s na Alpha 21, com 36 chamadas de OCR em ambas. Passaram 161 testes, `verify.py`, os dois ZIPs sem MSIX e a sintaxe do instalador.

**Pós-instalação — TA-007.A.1.** Os 46 componentes e as três ações conferem com o pacote. Os scripts instalados reproduziram os quatro individuais e o consolidado byte por byte. Conferir RENAVAM e chassi no original. Validação no Windows pendente.

**Histórico da 4.1.0-alpha.21.** [TA-004.F](docs/Melhorias-Futuras.md#qualidade-e-cobertura) implementado antes da proposta de nomes do TA-005. Uma janela por seleção com imagens nas três ações. Padrão atual ou inclusão explícita de GPS, autoria e software. Alpha 21 instalada no M1, sem publicação.

Passaram 156 testes, `verify.py`, verificação dos dois ZIPs sem MSIX, compilação do AppleScript e sintaxe das ações e do instalador. As três ações do pacote Mac processaram uma foto fictícia nos dois modos com escolhas simuladas. Cópia em memória, original preservado. Próxima validação gráfica — interação com a janela no Finder e no Explorador.

**Pós-instalação da Alpha 21.** Os 46 componentes e as três ações coincidem com o pacote. Os scripts instalados reproduziram os oito Markdown dos dois lotes. GPS e software conferidos com a fonte. Cópia em memória e cancelamento sem saída, com respostas simuladas. Ver [TA-004](docs/Testes-Aleatorios/TA-004.md).

**Histórico da 4.1.0-alpha.20.** [TA-004.A a D](docs/Melhorias-Futuras.md#qualidade-e-cobertura) implementados no núcleo comum. Metadados separados da transcrição e cronologia de captura no Inteligente. GPS e autoria dependem de escolha explícita por variável de ambiente. Alpha 20 instalada no M1, sem publicação.

No M1 passaram 151 testes, `verify.py` e a sintaxe do instalador. Conferidos os dois ZIPs sem MSIX, quatro formatos de documento e três fotos. O teste de cópia usou saída em memória. Quatro lotes após ajuste dos PNGs temporários levaram 45,35 s na Alpha 20 e 48,14 s na Alpha 19, com transcrições iguais. Ver [método, tempos e limites](docs/Testes-Aleatorios/TA-004.md). Próxima validação do TA-004 no Windows quando disponível.

**Pós-instalação da Alpha 20.** Os 45 componentes e as três ações conferem com o pacote. Os scripts instalados reproduziram os três individuais e o consolidado byte por byte. Cronologia e opções padrão verificadas. Texto de cópia conferido em memória.

**Histórico da 4.1.0-alpha.19.** [TA-002.A a C](docs/Melhorias-Futuras.md#qualidade-e-cobertura) implementados para listas datadas de três colunas. No M1 passaram 138 testes, `verify.py` e a verificação de sintaxe do instalador. Dois ZIPs verificados, sem MSIX. Alpha 19 instalada no M1, sem publicação.

O [reteste da lista](docs/Testes-Aleatorios/TA-002.md) separou os lados no individual e no Inteligente. Permanecem lacunas e erros de grafia. Mediana de 3,342 s contra 3,295 s na Alpha 18. Carta e bilhete iguais exceto pelo rodapé.

**Pós-instalação da Alpha 19.** Os 43 componentes e as três ações coincidem com o pacote. Pelo Automator, a conversão reproduziu byte por byte o Markdown recebido. O Inteligente confirmou as duas tabelas, uma divergência e quatro pendências. Originais preservados.

**Histórico da [4.1.0-alpha.18](VERSIONAMENTO.md) — [TA-001.A e TA-003.A](docs/Melhorias-Futuras.md#qualidade-e-cobertura) implementados e testados no M1.** O Inteligente agrupa avisos de baixa confiança por origem. A leitura de fotos corrige a orientação por conteúdo quando há evidência. Instalação manual confirmada pelos scripts instalados e pelos rodapés. Sem publicação.

Passaram 128 testes unitários, `verify.py` e a sintaxe do instalador. Conferidos os dois ZIPs, sem MSIX no Mac. O lote local de oito arquivos preservou os originais. Conferidos os rodapés individuais e o consolidado. Na [comparação com a Alpha 17](docs/Testes-Aleatorios/TA-003.md), três rodadas de sete imagens levaram 37,87 s contra 43,77 s. A amostra é pequena. Escrita cursiva e folhas sobrepostas ainda exigem conferência.

**Pós-instalação da Alpha 18.** As três ações e os 42 componentes conferidos coincidem com o pacote. O conversor instalado reproduziu os três Markdown recebidos byte por byte. Os intervalos do Inteligente conferem com os 103 avisos em arquivo único e lote. Originais preservados. A carta voltou à ordem de leitura esperada, com erros de grafia e aviso de margem. A tabela do [TA-002](docs/Testes-Aleatorios/TA-002.md) ainda mistura registros das duas páginas. Teste por script, sem clique no Finder ou escrita na área de transferência.

**Histórico da etapa 4.8 na Alpha 17.** Duas rodadas com cinco PDFs e duas fotos, sem falhas. Conferidos os sete individuais e o consolidado. Duas grafias alternativas recuperadas, um vínculo parcial com CPF preferencial, seis perfis e três coincidências de sobrenomes preservados. Permanecem duas divergências de RENAVAM e 14 pendências, incluindo as duas grafias e um motor parcialmente encoberto. Originais e Markdown anteriores intactos.

## Validações pendentes conforme disponibilidade do ambiente

| Ordem | Tarefa | Como saber que terminou |
| --- | --- | --- |
| 1 | [TA-004.F.1 — Privacidade das fotos](docs/Melhorias-Futuras.md#qualidade-e-cobertura) | Validar a janela no Finder e no Explorador quando disponível. |
| 2 | [TA-004.E — Metadados](docs/Melhorias-Futuras.md#qualidade-e-cobertura) | Repetir no Windows quando disponível. |
| 3 | [TA-002.D — Conferência da lista](docs/Melhorias-Futuras.md#qualidade-e-cobertura) | Ampliar os gabaritos e repetir no Windows quando disponível. |
| 4 | [TA-003.B — Ampliar a validação](docs/Melhorias-Futuras.md#qualidade-e-cobertura) | Conferir fotos com folhas sobrepostas e repetir no Windows quando disponível. |
| 5 | [4.8 — Conferência pós-instalação](docs/Melhorias-Futuras.md#rodada-4--documentos-e-identificadores-veiculares) | Conferir os rodapés, grafias, vínculos e alertas no Finder. Repetir a regressão 4.8-W ao acessar Windows. |

Consulte os [testes aleatórios](docs/Testes-Aleatorios/) ao iniciar e antes de concluir cada versão. A coleta de novos casos preserva a ordem acima.

## Ao trocar de Mac

- Antes de sair, atualizar este arquivo e o [checklist](docs/Melhorias-Futuras.md). Registrar o que mudou, testes, limitações e o próximo passo.
- Um commit local fica no Mac de origem. Para levar o trabalho ao outro Mac, enviar ao GitHub quando autorizado ou transferir um [bundle pelo AirDrop](DESENVOLVIMENTO.md#m1--primeira-cópia).
- No destino, conferir `git status -sb` e `git log -1 --oneline`. Com a main limpa e os commits já enviados, executar `git pull --ff-only origin main`. Conferir o commit recebido e reler este arquivo.

## Última entrega e ambiente

Em 30/12/2026, a Rodada 3 terminou com a pré-release
[v4.1-alpha.2.6.30](https://github.com/samucanews/SamuelOCR/releases/tag/v4.1-alpha.2.6.30)
no commit `73729e6`. Os testes do GitHub Actions passaram em macOS e Windows.

### Ambiente local

O Mac mini já usa `~/Projetos/SamuelOCR`. Consulte [as decisões do projeto](CONTEXTO.md).

**M1 — 4.1.0-alpha.50 instalada.** Na verificação anterior, com a Alpha 4, as três ações estavam registradas no macOS.
Os scripts instalados de conversão e Markdown Inteligente processaram um PNG
e um PDF fictícios. Os cinco Markdown novos receberam o rodapé da Alpha 4.
O teste não incluiu o clique no Finder nem a escrita na área de transferência.
O teste com rede bloqueada foi feito na versão anterior, 4.1-alpha.2.6.30.

A instalação é manual pelo usuário. Entregar o comando e só instalar mediante pedido expresso. Conferir a versão instalada pelos rodapés de uma nova conversão quando disponíveis. Ver [guia local](DESENVOLVIMENTO.md).
