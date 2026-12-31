# SamuelOCR — melhorias futuras

Retomar com exemplos de uso ou falhas reproduzíveis. Usar amostras fictícias ou anonimizadas nos testes versionados.

Consulte a [ordem de trabalho e o ponto de retomada](../STATUS.md). Os números de cada frente identificam tarefas dentro dela.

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

Os [testes aleatórios](Testes-Aleatorios/) reúnem observações e propostas para avaliação. Ao incorporar uma melhoria, cite a ficha correspondente na tarefa.

- [ ] Calibrar confiança por campo com amostras de referência. Medir separadamente reconhecimento, dígitos verificadores, vigência e restrições.
- [ ] Ampliar a identificação de espelho, RENACH e código de segurança por geração e posição, sem confundir com registro ou CPF.
- [ ] Incluir gerações antigas e novas conforme surgirem amostras. Testar fotos inclinadas, cópias monocromáticas e páginas com vários titulares.
- [ ] Comparar modelos de IA com o mesmo lote fictício e gabarito separado. Medir trocas de titular, inferências indevidas e dados ausentes.
- [ ] Avaliar acesso opcional às evidências detalhadas por campo, sem repetir tentativas completas do OCR no consolidado.

## Distribuição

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
