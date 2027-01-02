# SamuelOCR — melhorias futuras

Retomar com exemplos de uso ou falhas reproduzíveis. Usar amostras fictícias ou anonimizadas nos testes versionados.

Consulte a [ordem de trabalho e o ponto de retomada](../STATUS.md). Os números de cada frente identificam tarefas dentro dela.

## Fluxo de trabalho

- [ ] **GIT-02 — Alphas 47 a 50.** Revisão e envio pelo usuário. Concluir quando a main remota corresponder ao commit enviado e o fluxo Pacotes e testes desse commit passar no macOS e no Windows. Sem criar release.

- [x] **[TA-020](Testes-Aleatorios/TA-020.md) — Alpha 50.** Reconhecer contas de energia pelo conteúdo, formar nomes nos três níveis e exibir o contexto por página no Inteligente. Conferir com dois PDFs de nomes neutros sem novo OCR para nomear.
- [ ] **TA-020.1 — Pós-instalação.** Confirmar os nomes no Finder e no Explorador, testar outros emissores e ampliar a leitura de competências degradadas sem deduzir meses do vencimento.

- [x] **TA-005.B.5 — Alpha 49 · Confirmação das cópias.** Selecionar Criar cópias primeiro, manter Voltar à prévia em segundo e encerrar sem janela de sucesso. Uma falha na criação do lote deve gerar um único aviso. Manter as confirmações de renomeação e reversão.

- [x] **TA-005.B.3 — Alpha 48 · Organização em nova pasta.** Implementação local ligada ao [TA-005](Testes-Aleatorios/TA-005.md). A prévia indica a pasta datada e o relatório. Conferir os três níveis, uma cópia fiel por item e um único consolidado sem repetir o OCR. Cancelamento e falhas de publicação devem preservar originais e destinos.
- [ ] **TA-005.B.4 — Pós-instalação.** Conferir no Finder e no Explorador a prévia e a pasta final com um e vários arquivos, edição, retirada, colisões e cancelamento.

- [x] **MAC-01 — Serviços do Finder.** Retirar localmente a ação externa de envio, com backup reversível. Confirmar sua ausência no registro do macOS e preservar as quatro ações do SamuelOCR. O instalador continua limitado aos serviços do projeto.

- [x] **GIT-01 — Envio e conferência manuais.** Regra registrada em [AGENTS.md](../AGENTS.md) para todas as conversas. Somente quando solicitado, entregar ao usuário os comandos de revisão, envio e verificação do commit e dos testes remotos. Executar essas operações por ele apenas mediante delegação específica.

## Validações matemáticas e conferência documental

Prioridades recuperadas da proposta original para a Alpha 5. A numeração vale para esta lista e preserva a ordem da proposta. A Rodada 4 de documentos veiculares segue com seu próprio planejamento.

| Prioridade | Implementação | Situação |
| --- | --- | --- |
| 1 | CNM de matrículas imobiliárias | Implementado. [Cálculo e limites](Calculos/Guia-CNM-CNJ.md) |
| 2 | Cruzamento entre CNM e matrícula | Parcial. Compara matrícula e livro, quando legíveis, no cabeçalho da mesma página. |
| 2.1 | Divergências do CNM no Markdown Inteligente | Corrigido e testado localmente em `4.1.0-alpha.3`. |
| 2.2 | Cabeçalho tabular, CNM e escritura | Testado localmente em `4.1.0-alpha.4`. |
| 2.3 | [Registro anterior e colisão de números](Registro-Imobiliario-Historico.md) | Implementado e testado no M1 em `4.1.0-alpha.5`. |
| 3 | Processos judiciais CNJ | Pendente |
| 4 | Boletos bancários | Pendente |
| 5 | Contas de consumo e arrecadação | Pendente |
| 6 | Cadastro Imobiliário Brasileiro (CIB) | Pendente |
| 7 | Inscrição estadual de Minas Gerais | Pendente |
| 8 | Chaves de notas fiscais | Pendente |
| 9 | Matrículas de certidões civis | Implementado. [Cálculo e limites](Calculos/Guia-Registro-Civil-CNJ.md) |
| 10 | Composição financeira de contratos | Pendente |
| 11 | Valores numéricos e por extenso | Pendente |

### 2 e 2.1 — Cruzamento imobiliário

- [x] Reproduzido em teste manual com texto fictício. Usou-se o caso do CNM `123456.3.0000042-28` em três arquivos. No primeiro, o cabeçalho indica matrícula 42 e livro 3. No segundo, matrícula 43 e livro 3. No terceiro, o CNM e o cabeçalho ficam em páginas distintas.
- [x] 2.1 — [Teste automatizado](../tests/test_cnm.py) com uma divergência no segundo arquivo. O resumo preserva a coincidência dos códigos e mostra o conflito de matrícula ou livro uma vez por ficha, com arquivo e página.
- [x] 2.2 — Reconhecer a matrícula na primeira coluna da ficha antiga. Relacionar a escritura pela matrícula, número do registro de imóveis e município. Conferir origem da leitura e páginas. Testar homônimos de outras serventias e CNMs incompatíveis.
- [ ] Ampliar a cobertura de modelos e comparar CNM e cabeçalho em páginas distintas somente com evidência de continuidade da ficha. Conferir divergências de OCR nos atos sem presumir que indicam imóveis diferentes.

### Registro imobiliário histórico

- [x] 2.3 — Separar matrícula atual, livro de notas e registro anterior. Testar a colisão de número em livros distintos e a referência comum à escritura e à ficha. [Metodologia e critérios de aceitação](Registro-Imobiliario-Historico.md).
- [x] 2.3.1 — Alpha 6. Teste pós-instalação no M1 concluído com um único alerta comparativo. Quando nome completo e contexto forem compatíveis, apontar CPFs que diferem em um dígito entre escritura e ficha. Mostrar posição, fontes e resultado de cada cálculo, sem unir pessoas ou substituir o original. Testar também homônimos e ausência de filiação. Contar a ocorrência uma vez.
- [ ] 2.4 — Ler atos tabulares e continuidade no verso. Separar datas e alterações da descrição do imóvel.
- [ ] 2.4.1 — Testar R1 e R2 em colunas, inclusive confusão entre 1 e l. Conferir se a descrição de AV-3 legível no texto chega ao resumo, sem inferir situação atual.
- [ ] 2.5 — Relacionar direitos e restrições aos atos, com fonte, limites e pendências. Manter moedas históricas e processos antigos em frentes separadas.

### Belo Horizonte — IPTU e ITBI

**Planejamento futuro.** O [leitor de índices](../core/iptu_bh.py) já separa os campos, preserva o DV impresso e aponta algumas dúvidas de OCR. Não calcula o DV nem consulta a Prefeitura. O índice municipal é distinto do Cadastro Imobiliário Brasileiro da prioridade 6.

#### O que foi possível verificar

- **Estrutura oficial.** O [art. 2º do Decreto municipal 17.115/2019](https://fazenda.pbh.gov.br/internet/legislacao/formkey.asp?key=931) define 15 posições alfanuméricas. São 3 para zona fiscal, 4 para quarteirão, 4 para lote, 3 para inscrição e 1 para o dígito verificador. O artigo não apresenta o cálculo. Verificar como os espaços dos sufixos aparecem no impresso, no CSV e no OCR.
- **Cálculo ainda em pesquisa.** Uma [calculadora independente](https://www.digitoverificador.com/pt/brasil/digito-verificador-indice-cadastral-belo-horizonte) descreve letras opcionais e final `X`. O autor relata coincidência em 332.683 índices de Centro-Sul, Barreiro e Norte. Não reproduzimos o teste nem localizamos fórmula oficial nas fontes consultadas. Evitar enviar dados de clientes à calculadora.
- **Dados primários.** O [cadastro do Barreiro de janeiro de 2026](https://dados.pbh.gov.br/dataset/cadastro-imobiliario/resource/367684a4-6b87-468b-a9bc-0489d3c53923) documenta índice e logradouro. O [relatório de ITBI de abril de 2026](https://dados.pbh.gov.br/dataset/itbi-relatorios/resource/9739d3c2-0f38-4aff-9c68-877df748f2ae) separa valor declarado e base de cálculo. A pesquisa conferiu metadados públicos, sem importar ou validar registros dos CSVs.
- **Descoberta de fontes.** O [catálogo da Base dos Dados](https://basedosdados.org/dataset/9b27a7d8-c310-42d8-a312-631588ad4ba0) indica cobertura de junho de 2022 a maio de 2024. Priorizar as publicações municipais. Avaliar o [MCP](https://github.com/basedosdados/mcp) e o [SDK Python](https://github.com/basedosdados/sdk/blob/master/python-package/README.md) apenas para pesquisa, conferindo credenciais e custos antes de usar BigQuery.

#### Ordem sugerida quando a frente for retomada

- [ ] **BH.1 — Leitura.** Comparar o Markdown individual e o Inteligente com exemplos fictícios. Variar espaços, zeros iniciais, letras, final `X`, município incerto e guias de outras cidades. Preservar alternativas e fontes, sem completar posições ausentes com zeros.
- [x] **BH.1.1 — Município emissor.** Alpha 6. Teste pós-instalação no M1 concluído com emissor coincidente no individual e no consolidado. Reconhecer o cabeçalho da prefeitura dividido entre linhas, inclusive com sigla da guia entre os campos. Separar município emissor e endereço do contribuinte. Testar outras cidades e rótulos incompletos.
- [ ] **BH.2 — Bases da PBH.** Avaliar Barreiro, Centro-Sul e Hipercentro. Verificar cobertura, sobreposição, datas, campos, tamanho, frequência de atualização, atribuição e permissões de redistribuição de cada conjunto.
- [ ] **BH.3 — Consulta local opcional.** Avaliar SQLite e pacotes separados de cadastro e transações. Registrar origem, data de referência e versão. Avaliar atualizações via GitHub Actions. Manter a conversão offline sem os pacotes e sem transmitir documentos, índices ou endereços.
- [ ] **BH.4 — Índice e endereço.** Buscar nos dois sentidos. Sugerir leituras semelhantes, como `S` e `5`, sem alterar o original. Mostrar candidatos quando houver várias unidades. Distinguir ausência de cobertura, índice não localizado e conflito entre dados.
- [ ] **BH.5 — Dígito verificador.** Procurar documentação municipal e conferir a hipótese independente em amostras de outras regionais e períodos. Registrar exceções, inclusive letras e `X`. Só ativar regra confirmada, com [guia de cálculo](Calculos/README.md), limites, exemplos fictícios e testes compartilhados. A pesquisa do DV não bloqueia a comparação cadastral.
- [ ] **BH.6 — Cruzamento.** Comparar matrícula, IPTU, certidão de quitação, contrato e ficha cadastral com a base local. Mostrar por campo o valor de cada fonte, arquivo, página, data da base e dúvida. Conferir endereço, CEP, áreas equivalentes, fração ideal e vagas. Separar apartamento e garagem, testar repetições e conferir os totais do consolidado.
- [ ] **BH.7 — Histórico de ITBI.** Estudar período, localização, área adquirida, fração, padrão construtivo e data de quitação. Separar preço declarado de base tributária. Identificar aquisições parciais, transações atípicas e vendas de várias unidades.
- [ ] **BH.8 — Comparáveis.** Avaliar referência complementar por mediana do valor declarado por m². Mostrar período, filtros, tamanho da amostra e limitações. Omitir estimativa sem comparáveis suficientes. Não apresentar o resultado como laudo.

Uma leitura confiável, um DV compatível e uma coincidência com uma base datada respondem a perguntas distintas. Nenhum desses resultados comprova titularidade, autenticidade ou quitação.

## Distribuição e versão

- [x] V.1 — Adotado o [padrão de versionamento](../VERSIONAMENTO.md) com identificação centralizada e leitura de rodapés antigos.
- [x] V.1.1 — Atualizar o Finder do M1 para a Alpha 4 e conferir os rodapés individuais e do consolidado em uma nova conversão.
- [ ] V.2 — Validar o MSIX no Windows e confirmar a atualização do menu da versão anterior para a nova.

## Automação e integrações

- [ ] Exportar JSON opcional com versão do esquema, valor, alternativas, marcadores e origem por arquivo, página e motor. Manter o Markdown como saída padrão.
- [ ] Definir um esquema comum para pessoas, entidades, identificadores, datas, evidências e alertas, com regras específicas para CNH, RG, CRLV, certidão e comprovante.
- [ ] Avaliar integrações com sistemas externos mediante escolha explícita do usuário.
- [ ] Avaliar preenchimento assistido de formulários com revisão antes do envio.

## Excesso de alertas em capturas de tela

Na versão 4.1-alpha.2.6.19, com Apple Vision como leitura principal, 33 das 45 linhas de quatro capturas receberam alertas. Em 26 dessas linhas, o domínio e o horário estavam corretos. Os sete campos incorretos ou ausentes foram sinalizados. A amostra é pequena e inclui capturas com trechos sobrepostos.

- [x] Agrupar avisos repetidos por campo e linha no Markdown Inteligente. Manter alternativas e fontes na auditoria.
- [ ] Separar a baixa confiança em ícones e textos vizinhos da incerteza no próprio campo. Conferir ambiguidades como rn/m, l/i e 0/O sem substituir grafias automaticamente.
- [ ] Comparar os motores em novas capturas anonimizadas, com temas claros e escuros. Medir alertas desnecessários e erros sem aviso por campo. Reduzir as 26 linhas corretas sinalizadas sem perder os sete alertas necessários nesta amostra e repetir os testes de CNH.

Na etapa 12 (4.1-alpha.2.6.25), a comparação local com Tesseract passou de 23 para 19 linhas corretas com alerta, mantendo aviso nos dez campos incorretos e as 45 linhas de origem. As oito CNHs permaneceram iguais, salvo a versão. Ao reconsolidar os MDs anteriores do Mac, os sete erros conhecidos continuaram sinalizados. Ainda falta repetir a extração com Apple Vision nesta versão e ampliar a amostra.

## Qualidade e cobertura

**02/01/2027.** Alpha 47 instalada no M1. A tabela registra o estágio de cada teste à época. O [TA-018](Testes-Aleatorios/TA-018.md) reúne as verificações da Alpha 46. TA-019.1 conferida por script. Retomar BH.1.

| Alpha | Tarefa | Critério de conclusão |
| --- | --- | --- |
| 22 | [TA-007.A — Escolha do motor em manuscritos](Testes-Aleatorios/TA-007.md) | Implementada e testada no M1. A leitura dos cálculos passou a priorizar os valores anotados. Preservar alternativas e controles sem OCR extra. |
| 23 | [TA-007.B — Folhas sobrepostas](Testes-Aleatorios/TA-007.md) e [TA-006.3 — Protocolos lado a lado](Testes-Aleatorios/TA-006.md) | Instalada e verificada no M1. Blocos separados, trechos incertos preservados e controle, horário e valor associados por lado. |
| 24 | [TA-006.1 e 2 — Placas e margens](Testes-Aleatorios/TA-006.md) | Instalada e verificada no M1. Até duas chamadas por campo duvidoso, placa do CRLV preservada e cabeçalho da autorização recuperado. Aumento médio de 0,68% no lote de sete fotos, dentro da meta de menos de 1% nesta amostra. |
| 25 | [TA-007.C — Listas e totais](Testes-Aleatorios/TA-007.md) | Instalada e verificada no M1. Associa nomes e valores por linha e distingue soma compatível, divergente e inconclusiva sem OCR extra. |
| 26 | [TA-005.A — Nomes dos Markdown](Testes-Aleatorios/TA-005.md) | Instalada e testada pelos scripts no M1. Prévia, três níveis, nomes de origem seguros, proteção contra colisões e reaproveitamento da leitura. |
| 27 | [TA-005.B — Organização opcional dos originais](Testes-Aleatorios/TA-005.md) | Instalada e testada pelos scripts no M1. Ação independente, prévia editável, cópia e renomeação reversível com confirmação e destino exclusivo. |
| 28 | [TA-005.C — Áreas e nomes de matrículas](Testes-Aleatorios/TA-005.md) | Implementada e testada no pacote local do M1. Apresentar m², conservar a auditoria, distinguir imóvel e titular, respeitar os três níveis e evitar OCR extra. |
| 29 | [TA-005.C.3](Testes-Aleatorios/TA-005.md) e [TA-008](Testes-Aleatorios/TA-008.md) | Implementada e testada no pacote local. Confirmar número separado pelos atos, distinguir lote e casa, sinalizar omissões e manter a auditoria. |
| 30 | [TA-008.2 — Leitura de matrículas](Testes-Aleatorios/TA-008.md) | Testada no pacote local do M1. Acentos e palavras partidas, unidades prováveis e aviso para medidas incertas nas duas saídas. |
| 31 | [TA-008.4 — Nomenclatura de matrícula e IPTU](Testes-Aleatorios/TA-008.md) | Implementada no pacote local. Distinguir ficha, protocolo e cadastro, conservar zeros e evitar OCR extra. |
| 32 | [TA-008.6 — Leitura e comparação de versões](Testes-Aleatorios/TA-008.md) | Testada no pacote local. Conferir descrições, reduzir duplicações, dispensar OCR redundante e sugerir fontes por página sem perder a origem. |
| 33 | [TA-009](Testes-Aleatorios/TA-009.md) e [TA-008.8](Testes-Aleatorios/TA-008.md) | Testada no pacote. Confirmar dados das fichas e da versão compactada com o texto disponível. |
| 34 | [TA-010.1–4 — Fichas antigas e áreas](Testes-Aleatorios/TA-010.md) | Implementadas e testadas no pacote local. Alerta de área nos dois modos, números e endereços confirmados, 14 casos nos três níveis. |
| 35 | [TA-010.5 — Nomes pelo conteúdo](Testes-Aleatorios/TA-010.md) | Pacote testado. Texto reaproveitado e 14 controles conferidos nos três níveis e nos dois modos. |
| 36 | [TA-010.8 — Descrições gerais](Testes-Aleatorios/TA-010.md) | Pacote testado com leituras da Alpha 35. Títulos, seleção padrão e aviso de privacidade preservados. |
| 37 | [TA-011 — Arquivos indisponíveis](Testes-Aleatorios/TA-011.md) | Pacote testado. Isolar falhas, listar motivos e repetir só os pendentes sem forçar downloads nem repetir conversões válidas. |
| 38 | [TA-012 — Comprovantes e capturas](Testes-Aleatorios/TA-012.md) | Testado em pacote. Doze leituras com títulos nos dois modos e três níveis. |
| 39 | [TA-013 — Título principal](Testes-Aleatorios/TA-013.md) | Pacote testado. Comparar cabeçalhos e distinguir dados citados no corpo. |
| 40 | [TA-014 — Assunto e objeto](Testes-Aleatorios/TA-014.md) | Pacote testado nos dois contratos. Assunto antes de fórmulas introdutórias, referência corroborada e data de fecho. |
| 41 | [TA-015 — Capas e subtítulos](Testes-Aleatorios/TA-015.md) | Pacote local testado nos dois modos. |
| 42 | N1 — Nomenclatura universal | Pacote local verificado nos dois modos. |
| 43 | N2 — Títulos quebrados e nome do consolidado | Duas autorizações validadas nos dois modos com prévias simuladas. |
| 44 | N3 — Pasta com assunto | Pacote local testado nos três níveis com duas autorizações. |
| 45 | [TA-016 — Guias em colunas](Testes-Aleatorios/TA-016.md) | Pacote local testado nos três níveis com sete guias. |
| 46 | [TA-017 — Lotes mistos](Testes-Aleatorios/TA-017.md) | Instalada no M1. Saídas conferidas em dois lotes. |
| 47 | [TA-019 — Telefones e Pix](Testes-Aleatorios/TA-019.md) | Instalada no M1. Nota conferida nos dois modos e tempos registrados. |

Conferir as duas saídas e comparar tempos com a versão anterior em cada etapa. Retomar os [índices de BH](#belo-horizonte--iptu-e-itbi) depois dessa sequência.

- [x] **TA-005.C.1 — Pós-instalação no M1 por script.** Nomes previstos e gravados, cópias, áreas, auditoria, rodapés, referências e tempos conferidos. Diálogos do Finder não exercitados.
- [ ] **TA-008.1 — Pós-instalação.** M1 validado por script com três níveis, prévia de conflito, índice e cópias. Faltam diálogos visuais do Finder e Windows.
- [x] **TA-008.2 — Implementada e testada no pacote.** Ampliar acentuação em remissões e níveis e avaliar palavras partidas e unidades incertas. Conferir as duas saídas mantendo auditoria, nomes próprios e números intactos, sem novo OCR.
- [x] **TA-005.C.3 — Acentuação contextual.** Em matrículas, apresentar “município” em “neste municipio de” na leitura normalizada individual e Inteligente. Preservar a transcrição bruta, nomes próprios e identificadores. Testar casos ambíguos sem OCR adicional.
- [ ] **TA-005.C.2 — Windows.** Repetir os testes de matrícula com e sem RapidOCR, incluindo caminhos longos, colisões e preservação dos originais.
- [ ] **TA-008.3 — Pós-instalação da Alpha 30.** Conferida por script no M1. Diálogos visuais e Windows pendentes.
- [ ] **TA-008.5 — Pós-instalação da Alpha 31.** Três níveis e índice conferidos por script no M1, com prévias simuladas. Dois IPTUs reais resultaram em nomes genéricos, corrigidos no pacote da Alpha 32. Pendentes diálogos visuais e Windows.
- [x] **TA-008.6 — Implementada e testada no pacote da Alpha 32.** Conferidos unidade, porta e áreas na descrição recuperada, indicação das páginas sem OCR de fundo, redução de trechos duplicados com auditoria e comparação entre versões. Dois IPTUs reais com inscrições distintas. Lote sem aumento de tempo na rodada do M1.
- [ ] **TA-008.7 — Alpha 32 instalada no M1.** Lote de sete arquivos em 110,39 s. Três níveis, cópias e índice verificados por script. Pendentes diálogos do Finder e Windows.
- [x] **TA-008.8 — Corrigida no pacote da Alpha 33.** Confirmados município e UF nas duas versões e nos dois modos, sem OCR adicional.
- [x] **[TA-009 — Fichas de outros ofícios](Testes-Aleatorios/TA-009.md).** Pacote da Alpha 33 testado nos dois lotes. Quatro títulos detalhados recuperados. Nomes de controle preservados e versão compactada corrigida.
- [ ] **TA-009.1 — Alpha 33 instalada no M1.** Onze controles nos três níveis, prévias simuladas, cópias, tempos e índice conferidos. Pendentes diálogos reais do Finder e execução no Windows.
- [x] **TA-010.1–4 — Alpha 34.** Área por página e campo, separadores duplicados, ato do registro anterior em coluna própria e descrições de fichas antigas. Confirmados os dois títulos antes genéricos e preservadas as transcrições.
- [x] **TA-010.5 — Alpha 35.** Títulos locais com contexto, contagens e vocabulário restrito. Casos positivos e negativos testados.
- [ ] **TA-010.6 — Alpha 34 instalada no M1.** Verificados os 14 arquivos nos três níveis, alertas de área, cópias e tempo. Pendentes prévia visual no Finder e execução no Windows.
- [ ] **TA-010.7 — Pós-instalação da Alpha 35.** 14 controles verificados por script em 189,81 s, com alertas, rodapés e três níveis nos dois modos. Pendentes interface real e Windows.
- [x] **TA-010.8 — Descrições gerais.** Três níveis verificados em lote misto com prévias simuladas, sem alterar títulos nem avisos específicos por arquivo.
- [ ] **TA-010.9 — Após instalar a Alpha 36.** Conferir opções gerais, prévia, cancelamento e gravação no Finder e no Windows com seleção mista.
- [x] **TA-011 — Alpha 37.** Verificação antes de abrir, continuação do lote, isolamento das falhas, repetição seletiva e mensagens por motivo nos dois modos. Conferidos oito PNGs locais e indisponibilidade simulada.
- [ ] **TA-011.1 — Alpha 37 instalada.** Oito PNGs conferidos e repetição seletiva simulada com OCR real. Pendentes provedor real, interação visual e Windows.
- [x] **TA-012 — Alpha 38.** Identificar comprovantes, capturas e cabeçalhos sem expor dados de conta ou mensagens livres. Conflitos, duplicatas e três níveis testados no pacote.
- [ ] **TA-012.1 — Pós-instalação.** Repetir os dois lotes, conferir as prévias e os nomes nos três níveis, colisões e rodapés no Finder e no Windows.
- [x] **TA-013 — Alpha 39.** Distinguir o título de documentos citados, combinar tipo e assunto e conferir a data de encerramento nos dois modos. Verificados os três níveis e 23 controles.
- [ ] **TA-013.1 — Após instalação.** Validar nomes e cancelamento no Finder e no Windows com títulos de várias linhas e seleção mista.
- [x] **TA-014 — Alpha 40.** Preservar assunto, referência ao objeto e dados de fecho quando confirmados. Testados dois contratos nos três níveis e nos dois modos, ambiguidades, conflitos de nomes, anexos e desempenho.
- [ ] **TA-014.1 — Alpha 40 instalada no M1.** Dois contratos validados por script nos três níveis e nos dois modos, com aviso de privacidade, gravação sem sobrescrita e cancelamento simulados na prévia. Falta confirmar esses comportamentos na interface do Finder e no Windows.
- [x] **TA-015 — Alpha 41.** Identificar a capa sem o nome de origem, recuperar o modelo repetido e o assunto seguro. Verificados os três níveis, conflitos e datas em testes locais.
- [ ] **TA-015.1 — Alpha 41 instalada no M1.** Seis conversões por script aprovadas nos três níveis. Falta conferir a prévia visual do Finder e confirmar a mesma saída no Windows.
- [x] **N1 — Alpha 42.** Complementar [TA-015](Testes-Aleatorios/TA-015.md) com assuntos inéditos, nomes pessoais e sinais da abertura. Aceite nos três níveis em ambos os modos, GPS opcional sem nova leitura e comparação com Alpha 41.
- [ ] **N1.1 — Após instalação.** Nomes e GPS testados por script no M1. Pendente prévia visual no Finder. Conferir os mesmos fluxos no Windows.
- [x] **N2 — Alpha 43.** Reunir linhas do título, retirar interferências do formulário, preservar qualificadores, comparar leituras geral e especializada e nomear o consolidado. Aceite nos três níveis e nos dois modos com o par de autorizações. Pasta preservada.
- [ ] **N2.1 — Alpha 43 instalada no M1.** Nomes, prévia simulada, arquivo 00, índice e tempos conferidos nos três níveis em ambos os modos. Pendentes a prévia visual do Finder e a validação no Windows.
- [x] **N3 — Alpha 44.** Usar a opção C na pasta com prefixo fixo, assunto aprovado e data e hora. Conferidos os três níveis, arquivo único, cancelamento, conflitos e preservação das fontes, sem OCR adicional.
- [ ] **N3.1 — Após instalação.** Conferir no Finder e no Windows se a pasta indicada na prévia coincide com a gravada nos três níveis. Repetir uma seleção no mesmo minuto.
- [x] **TA-016 — Alpha 45.** [Guias de IPTU](Testes-Aleatorios/TA-016.md). Reaproveitar a conferência, separar as colunas preservando a grafia cadastral, confirmar exercício e localização, distinguir guias da mesma inscrição e explicar ausências ou conflitos na prévia. Sete individuais, consolidado e pasta verificados nos três níveis, sem novo OCR para nomear.
- [ ] **TA-016.1 — Após instalação.** Conferir as páginas da prévia e os nomes efetivos dos sete individuais, consolidado e pasta nos três níveis, inclusive as duas guias de uma unidade. Repetir as medições no Finder.
- [x] **TA-017 — Alpha 46.** [Lotes mistos](Testes-Aleatorios/TA-017.md). Priorizar ato sobre custas, alinhar colunas variáveis, aproveitar a conferência do índice e do CNM com ressalva e resumir tipos na pasta e no consolidado. Aceite em três níveis com quatro documentos e sete guias, sem OCR adicional para nomear.
- [x] **TA-018 — Saídas da Alpha 46 instalada.** [Conferência dos dois lotes](Testes-Aleatorios/TA-018.md). Verificados os 13 rodapés, nomes detalhados, vínculos e pastas. Planejador instalado simulado nos três níveis.
- [x] **TA-019 — Alpha 47.** Reconhecer celulares e fixos por contexto, comparar chaves numéricas, preservar CPF explícito e indicar conflitos. Conferir os dois modos e a transcrição no caso real.
- [x] **TA-019.1 — Instalação no M1.** Conferidos o Markdown recebido e as duas conversões por script. Telefone e chave preservados, sem falso aviso de CPF. Tempos na ficha.
- [ ] **TA-019.2 — Cobertura adicional.** Conferir a interface do Finder, repetir no Windows e ampliar a amostra de notas para comparar tempos e falsos positivos.
- [ ] **TA-017.1 — Prévia e desempenho.** Conferir a interface e separar o tempo de interação da conversão em rodadas equivalentes no Finder.
- [x] **DOC-46 — Fechamento da etapa.** Atualizar README, histórico, contexto, estado e planejamento até a Alpha 46. Conferir testes, pacotes e arquivos destinados ao Git. Manter a distribuição de instaladores separada da sincronização da main.
- [ ] **TA-005.B.1 — Pós-instalação no M1.** Quatro ações conferidas. Cópia, reversão, edição, retirada, cancelamento e Inteligente testados em duplicatas com respostas simuladas. [Resultados](Testes-Aleatorios/TA-005.md). Falta conferir visualmente os diálogos no Finder.
- [ ] **TA-005.B.2 — Windows.** Verificar menu clássico e Enviar para, prévia, cancelamento, conflitos, reversão e preservação de arquivos em duplicatas.
- [ ] **TA-005.A.1 — Pós-instalação no M1.** Scripts instalados conferidos com dez fotos, quatro opções e documentos fictícios. [Resultados](Testes-Aleatorios/TA-005.md). Falta validar visualmente a prévia, a troca de opção e o cancelamento no Finder.
- [ ] **TA-005.A.2 — Windows.** Verificar no Explorador diálogo, privacidade, duplicidades, cancelamento, caminhos longos e tempos com e sem RapidOCR.
- [x] **TA-007.C.1 — Pós-instalação da Alpha 25 no M1.** Componentes, ações, rodapés, somas, alertas e tempos verificados com oito e dez fotos. [Resultados](Testes-Aleatorios/TA-007.md).
- [ ] **TA-007.C.2 — Windows.** Repetir com e sem RapidOCR. Conferir associações, alertas, controles e tempos nas duas saídas.
- [x] **TA-006.4 — Pós-instalação da Alpha 24 no M1.** Scripts instalados verificados com sete fotos e lote adicional de oito. [Resultados](Testes-Aleatorios/TA-006.md).
- [ ] **TA-006.4-W — Windows.** Repetir com e sem RapidOCR. Conferir placas e alertas, cabeçalho e campos incompletos da autorização, controles e tempos nas duas saídas.
- [x] **TA-007.A.1 — Pós-instalação no M1.** Rodapés da Alpha 22, cálculos nas duas saídas, alternativa e controles conferidos pelos scripts instalados. [Resultados](Testes-Aleatorios/TA-007.md).
- [ ] **TA-007.A.2 — Windows.** Repetir as verificações das quatro fotos com e sem RapidOCR, conferindo alternativas e tempos.
- [x] **TA-007.B.1 e TA-006.3.1 — Pós-instalação da Alpha 23 no M1.** Sete fotos conferidas pelos scripts instalados nas duas saídas. [Método e tempos](Testes-Aleatorios/TA-007.md).
- [ ] **TA-007.B.2 e TA-006.3.2 — Windows.** Repetir a conferência de blocos, campos, prazos, originais e tempos, incluindo controles sem evidência de separação.

[TA-004](Testes-Aleatorios/TA-004.md) · Alpha 20 implementada e testada localmente no M1

- [x] **TA-004.A — Leitura local.** Conferir captura, fuso, equipamento, detalhes técnicos, arquivo, PDF e Office antes das conversões relevantes. Não inferir datas ausentes.
- [x] **TA-004.B — Apresentação.** Separar fontes no individual e ordenar capturas no Inteligente sem confundir texto, propriedades e datas do sistema.
- [x] **TA-004.C — Privacidade.** Conferir escolhas explícitas, GPS completo e desativação nas saídas, inclusive reuso, cópia e ZIP.
- [x] **TA-004.D — Regressão.** Verificar originais, pacotes e tempo em relação à Alpha 19, sem OCR adicional.
- [x] **TA-004.E.1 — Pós-instalação no M1.** Alpha 20 confirmada pelos scripts das ações instaladas. Reproduzir os quatro relatórios do lote de três fotos, conferir cronologia, privacidade e texto de cópia. [Resultados](Testes-Aleatorios/TA-004.md).
- [x] **TA-004.F — Privacidade das fotos.** Alpha 21 implementada e testada com respostas simuladas. Escolher os metadados uma vez por seleção antes do OCR nas três ações. Testar padrão, autorização explícita, cancelamento sem saída e separação em lotes mistos.
- [x] **TA-004.F.2 — Pós-instalação no M1.** Reproduzir os dois lotes de três fotos com os scripts instalados e conferir metadados, cópia e cancelamento com respostas simuladas. [Alpha 21 verificada](Testes-Aleatorios/TA-004.md).
- [ ] **TA-004.F.1 — Validação gráfica.** Após instalação manual, conferir no Finder e no Explorador a janela única, o botão padrão, as duas escolhas, o cancelamento e a ausência de pergunta para PDF isolado.
- [ ] **TA-004.E — Windows.** Conferir rodapé, cronologia, privacidade, cópia e tempos no Explorador com JPEG, HEIC, PDF e Office.

Os [testes aleatórios](Testes-Aleatorios/) reúnem observações e propostas para avaliação. Ao incorporar uma melhoria, cite a ficha correspondente na tarefa.

- [x] **TA-001.A — Resumo de baixa confiança.** Implementado e testado localmente na Alpha 18. A partir do [bilhete](Testes-Aleatorios/TA-001.md), indicar no Inteligente arquivo, página, motor e linhas com avisos, agrupando intervalos. Conferir com amostras fictícias de um arquivo e de lote que os avisos correspondem aos individuais, sem inflar divergências ou pendências, repetir transcrições ou executar OCR adicional. Incluir um controle sem avisos e um caso com muitos alertas como o [TA-002](Testes-Aleatorios/TA-002.md).
- [x] **TA-003.A — Orientação condicional de fotos.** [Carta de lado](Testes-Aleatorios/TA-003.md). Alpha 18 implementada e testada no M1. Conferir ordem do texto a 0°, 90°, 180° e 270°, EXIF correto e incorreto, avisos de incerteza e preservação do original. Comparar tempos com a Alpha 17 e verificar que controles legíveis dispensam novas tentativas de orientação.
- [x] **TA-003.A.1 — Conferência pós-instalação no M1.** Alpha 18 confirmada. Reproduzir os três Markdown dos casos TA-001 a TA-003, conferir rodapés, giro da carta e intervalos de baixa confiança por motor em arquivo único e lote. A tabela da Alpha 18 ainda mistura os lados do livro.
- [x] **TA-002.A — Escolha do motor.** Alpha 19 implementada e testada localmente no M1. Comparar a cobertura de linhas com data e duas colunas na [lista de presença](Testes-Aleatorios/TA-002.md). Manter o fluxo geral em casos incertos.
- [x] **TA-002.B — Páginas e colunas.** Reconstruir cada lado separadamente, manter omissões e isolar fragmentos ambíguos. Comparar datas apenas na mesma posição.
- [x] **TA-002.C — Fusão por região e linha.** Reaproveitar leituras alinhadas com origem e ressalvas. Validar a ordem no individual e no Inteligente, sem OCR adicional. Medir o tempo em relação à Alpha 18.
- [x] **TA-002.D.1 — Pós-instalação no M1.** Alpha 19 verificada pelo Automator. Reproduzir o Markdown recebido com a ação instalada e confirmar regiões, avisos e rodapés nas duas saídas da [lista](Testes-Aleatorios/TA-002.md).
- [ ] **TA-002.D — Ampliar a validação.** No Windows, comparar tempos e associações com e sem RapidOCR. Ampliar o gabarito para estimar erros sem alerta antes de estender a fusão a outros formatos.
- [ ] **TA-003.B — Ampliar a validação.** Repetir no Windows com e sem RapidOCR. Avaliar fotos com texto escasso, várias direções e folhas sobrepostas. Verificar se a origem dos trechos fica clara sem omitir texto ou atribuir a uma folha dados de outra.

- [ ] Calibrar confiança por campo com amostras de referência. Medir separadamente reconhecimento, dígitos verificadores, vigência e restrições.
- [ ] Ampliar a identificação de espelho, RENACH e código de segurança por geração e posição, sem confundir com registro ou CPF.
- [ ] Incluir gerações antigas e novas conforme surgirem amostras. Testar fotos inclinadas, cópias monocromáticas e páginas com vários titulares.
- [ ] Comparar modelos de IA com o mesmo lote fictício e gabarito separado. Medir trocas de titular, inferências indevidas e dados ausentes.
- [ ] Avaliar acesso opcional às evidências detalhadas por campo, sem repetir tentativas completas do OCR no consolidado.

## Desempenho do OCR

Manter Python 3.12. Usar a Alpha 24 como referência inicial. As 78 chamadas em sete fotos do [TA-006](Testes-Aleatorios/TA-006.md) incluem tentativas complementares úteis. O [TA-004](Testes-Aleatorios/TA-004.md) já reduziu a compressão dos PNGs de fotos.

- [ ] **PERF-01 — Medir por etapa (parcial).** [Primeira rodada no M1](Testes-Aleatorios/TA-006.md). Falta repetir e aferir o pico simultâneo. Separar tempo e quantidade por detecção de retângulos, Vision de texto, Tesseract por modo e recorte, preparo, gravação e lote completo. Concluir com uma referência repetível de tempos e pico de memória, sem guardar nomes, imagens ou texto nos registros.
- [ ] **PERF-02 — Evitar trabalho repetido (proposta).** Reutilizar a pontuação de cada ângulo na mesma correção de inclinação, inclusive na busca ampliada. Testar separadamente enviar o PNG em memória ao Tesseract, começando por recortes exclusivos dele. Preservar o arquivo quando compartilhado com o Vision. Conferir pixels, dimensões, ângulo, texto, caixas e confiança antes de adotar cada ajuste.
- [ ] **PERF-03 — Sobrepor etapas independentes (proposta).** Testar Vision e preparo em cinza simultâneos, descartando o preparo se houver giro. Avaliar dois arquivos independentes por vez em teste separado, com temporários isolados, ordem estável e retorno ao modo sequencial. Medir tempo e memória de todos os processos e verificar falhas e cancelamento.
- [ ] **PERF-04 — Reutilizar o auxiliar Vision (proposta condicionada às medições).** Se a inicialização pesar, testar um processo por lote no Mac, isolando solicitações e liberando imagens após cada resposta. Validar limites de tempo, reinício em falhas e ausência de mistura de dados entre documentos.

Para aceitar PERF-02 a PERF-04, alternar referência e candidato após aquecimento, com os mesmos arquivos e opções. Exigir ganho repetível acima da variação habitual, memória viável no M1 e nenhuma nova falha. Comparar Markdown individuais e Inteligente byte a byte, inclusive avisos e alternativas, e conferir campos críticos com gabarito. Incluir fotos inclinadas, placas fracas, listas, capturas escuras, PDFs e documentos genéricos. Repetir alterações comuns no Windows.

## Distribuição

- [ ] **DIST-02 — Python 3.14 (teste parcial, sem migração).** Em cópia isolada da Alpha 24 em desenvolvimento no M1, Python 3.14.11 instalou 52 pacotes. Passaram `uv pip check`, 175 testes e `verify.py` sem MSIX. No Windows x64, a simulação resolveu 47 pacotes com RapidOCR opcional. O instalador ainda exige 3.12. Para concluir, validar instalação e suíte no Windows, comparar as duas versões nessa plataforma e repetir no M1 com fotos difíceis antes de decidir a migração.
  - **DIST-02.M1 — Comparação concluída em 31/12/2026.** Mesmo ZIP Mac da Alpha 24, macOS 27.3.1, Vision e Tesseract 5.5.6, perfil padrão, sem Finder. Ambientes isolados com 49 pacotes em versões iguais e três adicionais de áudio no 3.14. Ambos passaram em `uv pip check`. Um PDF, um PNG e três JPEG fictícios (lista, recibo inclinado e veículo), na mesma ordem, com hashes preservados. As sete fotos dos TA-006 e TA-007 não estavam no repositório.
  - Após piloto no 3.12 e um aquecimento por versão, duas sequências 3.12, 3.14, 3.14, 3.12. Tempo de parede do lote inteligente com gravação dos individuais. No 3.12.16, 8,047 / 8,145 / 7,798 / 8,275 s (média 8,066 s). No 3.14.11, 8,206 / 8,054 / 7,982 / 7,836 s (média 8,019 s). Medianas do pico de memória residente informado por `/usr/bin/time -l` de 300,8 e 303,5 MiB, respectivamente, sem somar processos simultâneos.
  - Cinco individuais e consolidado idênticos por SHA-256 nas oito rodadas e nos dois aquecimentos, inclusive alternativas, avisos e rodapés. As 28 linhas principais coincidiram com o gabarito após normalizar espaços. Zero falhas. Manter 3.12 pelo ganho inconclusivo de 0,58% no 3.14.
- [ ] **DIST-01 — Python 3.15 (avaliação bloqueada).** No M1, a simulação com `uv pip install --dry-run --no-build` no Python 3.15.3 não encontrou pacote `cp315` de `onnxruntime`, exigido via Magika pelo MarkItDown 0.1.10. Manter 3.12. Para aprovar a migração, instalar as dependências em ambientes separados no Mac e Windows, passar a suíte e `verify.py` e comparar tempo e Markdown individual e Inteligente com o 3.12 em lote fictício.
- [ ] Avaliar pacotes independentes de Homebrew e da instalação manual do Python, incluindo atualização, licenças e assinatura.

## Rodada 3 — Vínculos entre pessoas e histórico documental

Rodada 2 concluída. Etapa 3.1 em teste local. As demais entregas podem ser independentes. Usar certidões de casamento como primeiro caso e manter a leitura genérica para os demais documentos. Cada conclusão deve indicar arquivo e página. Preservar a transcrição e sinalizar lacunas sem completar por suposição.

### 3.1 — Vínculo documentado (prioridade alta, complexidade média a alta)

- [x] 4.1-alpha.2.6.26 — Mostrar cônjuges, dados encontrados no assento, fontes e menções a averbações antes dos perfis. Reunir vias por matrícula compatível. Sem matrícula, sinalizar coincidências de cartório, livro, folha, termo e nomes.
- [x] 3.1.1 · 4.1-alpha.2.6.27 — Reprocessar seis Markdown de certidões e duas CNHs. Agrupar matrículas repetidas, reconhecer cabeçalhos com CPF e associar CNHs por nome e CPF compatível.
- [ ] Confirmar atribuição individual dos nomes quando a ordem muda. Preservar os pares impressos. Testar RG e CIN reais.

### 3.2 — Histórico de vias (prioridade alta, complexidade média)

- [x] 4.1-alpha.2.6.28 — Distinguir casamento, registro, emissão e averbação. Buscar emissão também no fechamento e em datas por extenso. Ordenar as vias do mesmo assento e destacar a mais recente confirmada. Manter vias sem data em separado.
- [x] Informar dias desde a emissão e data de referência. Comparar com limite de dias apenas quando informado pelo usuário ou destinatário. Não marcar a certidão como vencida por padrão.

- [x] Distinguir menções a CPF, alteração de nome, divórcio, dissolução e outras anotações. O título da seção sozinho não indica um ato.
- [x] Teste local com seis Markdown de certidões e duas CNHs. Fechamento isolado é provável. A assinatura eletrônica sozinha não define emissão.
- [ ] Ampliar testes com certidões reais de divórcio, alteração de nome e anotações manuscritas.

O prazo opcional é lido da variável de ambiente `SAMUELOCR_PRAZO_CERTIDAO_DIAS` no processo de conversão (1 a 99999 dias). Sem configuração, exibir apenas a idade das vias. A comparação usa datas expressas ou acompanhadas de assinatura com a mesma data.

### 3.3 — Cartório e limpeza de campos (prioridade média, complexidade média)

- [x] 4.1-alpha.2.6.29 — Normalizar ordinais como primeiro, 1º e 1° para comparação. Exigir CNS ou evidência adicional compatível, como município e subdistrito. Não unir cartórios de cidades diferentes. Cabeçalho truncado isolado deve gerar dúvida, sem divergência automática.
- [x] Vincular CNPJ e contato à serventia quando o contexto identificar o titular. Evitar duplicação em Dados por empresa. Tratar texto colado ao e-mail e resíduos de separadores na filiação sem cortar iniciais legítimas.

- [x] Teste com seis certidões e duas CNHs. Manter contatos de vias diferentes com suas fontes. Preservar a transcrição bruta.
- [ ] Ampliar a cobertura para outras denominações de serventia e validar com exemplos de outros estados.

### 3.4 — Nome do arquivo (prioridade média, complexidade baixa a média)

- [x] 4.1-alpha.2.6.30 — Comparar datas numéricas e com mês por extenso do nome com a emissão confirmada. Avisar sobre diferença citando ambas. Considerar outras datas do documento antes de alertar. Nunca renomear nem substituir dados automaticamente.

- [x] Exibir aviso no Markdown individual e nas pendências do consolidado. Distinguir fechamento provável de emissão expressa. Ignorar ano isolado, datas inválidas e datas de outros eventos encontrados na transcrição. Conferir cópias idênticas pelo nome de cada arquivo.
- [x] Reprocessar oito Markdown e verificar integridade. Quatro avisos, dois com emissão expressa e dois com fechamento provável.
- [ ] Ampliar o reconhecimento de datas integralmente por extenso, inclusive dia e ano em palavras.

### Testes de aceitação

- [ ] Usar cinco vias fictícias de um assento, duas com emissão apenas no fechamento. Esperar um vínculo, cinco emissões e destaque correto da última. Testar 97 dias com e sem limite de 90 dias.
- [ ] Testar duas datas discrepantes nos nomes (dia e ano), homônimos, averbação posterior, cartórios distintos com mesmo ordinal e documentos sem vínculo. Conferir o consolidado e os individuais em Mac e Windows.

## Rodada 4 — Documentos e identificadores veiculares

Manter a leitura geral em caso de dúvida. Documentar cada cálculo em [Calculos](Calculos/README.md) com fonte, alcance, exceções, exemplo fictício e testes antes de ativar a validação.

- [x] 4.1 — Alpha 7. Testes sintéticos no M1 concluídos nos individuais e no consolidado. Alpha 8 confirmada com CRLV impresso digitalizado ao lado do DPVAT. Manter a leitura geral em casos ambíguos ou de mera menção a uma placa. Reconhecer CRV e CRLV em papel, CRLV-e, ATPV-e e recibos de transferência. Identificar o modelo por rótulos e disposição dos campos.
- [x] 4.1.1 — Alpha 8. Corrigir a cópia dos módulos no macOS. Na atualização simulada de uma Alpha 7 incompleta, conferir todos os módulos instalados, converter PDF e imagem e gerar o consolidado sem falhas. Teste aprovado no M1.
- [x] 4.1.2 — Alpha 10. Reconhecer o CRLV-e quando um rótulo da coluna vizinha vier junto ao título eletrônico. Conferir individual e consolidado, mantendo leitura geral em títulos ambíguos.
- [x] 4.1.3 — Alpha 11. Reconhecer CRV quando o OCR juntar a sigla do órgão ao início do título. Exigir campos compatíveis e testar menções em texto comum, no individual e no consolidado.
- [x] 4.1.4 — Alpha 12. Reconhecer sigla do órgão e UF no fim do título veicular. Testar CRLV fotografado nos dois relatórios, manter exigência de campos próximos e rejeitar frases comuns.
- [x] 4.2 [RENAVAM](Calculos/Guia-RENAVAM.md) — Alpha 9 implementada e testada com dois PDFs no M1 — conferir a regra de módulo 11 e os formatos históricos. Preservar zeros iniciais e a leitura original. Comparar leituras divergentes do CRLV e DPVAT sem tratar o RENAVAM ou blocos de pagamento como CPF.
- [x] 4.2.1 — Alpha 10. Evitar que um RENAVAM já identificado reapareça como possível CPF em uma leitura alternativa sem rótulo legível. Preservar CPF explícito e a transcrição.
- [x] 4.3 — Alpha 12. Relê o chassi por recorte localizado e preserva as alternativas nos dois relatórios. No [VIN](Calculos/Guia-VIN.md), verificar estrutura, ano-modelo e aplicabilidade do dígito na posição 9. Evitar exigir esse dígito universalmente.
- [x] 4.4 — Alpha 13. [Placas antigas e Mercosul](Calculos/Guia-Placas.md) com releitura localizada. Distinguir placa atual, anterior e UF. Sinalizar confusões entre letras e números. Testar placa repetida com uma leitura corrompida.
- [x] 4.5 — Alpha 14. [Identificadores auxiliares](Calculos/Guia-Identificadores-Veiculares.md) com releitura localizada. Separar número do CRV, código de segurança e motor pela posição e pelos rótulos. Distinguir formato de cálculo. A triagem de códigos de segurança foi antecipada na 4.5.1.
- [x] 4.5.1 — Alpha 10. Identificar códigos de segurança com rótulo veicular sem gerar candidatos a CPF, domínio ou porta de rede. Preservar CPFs explícitos e endereços reais.
- [x] 4.6 — Alpha 15. Documentos antigos e fotos difíceis. Ordenar opções, separar números sobrepostos, atenuar tinta colorida e resumir alternativas sem perder auditoria. Em testes, comparar recortes locais, contraste e correção de perspectiva em impressos desbotados com fundos de segurança. Testar a separação das colunas do CRLV e DPVAT e divergências de potência entre motores de OCR.
- [x] 4.6.1 — Alpha 11. Avisar sobre CPF e RENAVAM identificados sem leitura numérica confiável em documentos veiculares, com página no individual e fonte no consolidado.
- [x] 4.6.2 — Alpha 11. Relê campos em recortes com dois níveis de contraste. Teste em foto de CRV e quatro PDFs no M1. Preservar leituras iniciais, distinguir a fonte e conferir os dígitos dos candidatos.
- [x] 4.6.3 — Alpha 15. Fotos parciais. Testar cortes reais ou simulados no título, nas bordas e nos campos. Com vários rótulos veiculares coerentes, indicar possível fragmento sem forçar o modelo. Reler apenas campos visíveis e sinalizar ausências. Manter leitura genérica em texto ambíguo.
- [x] 4.7 — Alpha 16. Markdown Inteligente — cruzar veículos, proprietários anteriores e atuais, compradores e vendedores com fonte por campo. Preservar divergências.
- [x] 4.7.1 — Alpha 16. Perfis veiculares. Associar nome, CPF ou CNPJ e papel pela posição no formulário. Testar CPF repetido em veículos distintos, CPF divergente em recorte e nomes com sobrenomes comuns. Mostrar coincidência nominal com fontes separadas, sem fundir pessoas nem inferir parentesco.
- [x] 4.8 — Alpha 17. Releitura localizada de nomes e empresas, vínculo parcial, CPF preferencial e revisão dos avisos. Regressão no M1 com fotos, PDFs e documentos gerais. Conferir individuais e consolidado, mantendo alternativas, perfis e sobrenomes.
- [ ] 4.8-W — Repetir a regressão no Windows com fotos, cópias, PDFs digitais e documentos gerais. Medir erros sem aviso e alertas indevidos. Conferir OCR e menu MSIX.
