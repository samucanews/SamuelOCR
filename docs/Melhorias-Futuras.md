# SamuelOCR — melhorias futuras

Itens para avaliar após a rodada 4.1-alpha.2.6.19. Só retomar com exemplos de uso ou falhas reproduzíveis. Usar amostras fictícias ou anonimizadas nos testes versionados.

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

- [ ] Calibrar confiança por campo com amostras de referência. Medir separadamente reconhecimento, dígitos verificadores, vigência e restrições.
- [ ] Ampliar a identificação de espelho, RENACH e código de segurança por geração e posição, sem confundir com registro ou CPF.
- [ ] Incluir gerações antigas e novas conforme surgirem amostras. Testar fotos inclinadas, cópias monocromáticas e páginas com vários titulares.
- [ ] Comparar modelos de IA com o mesmo lote fictício e gabarito separado. Medir trocas de titular, inferências indevidas e dados ausentes.
- [ ] Avaliar acesso opcional às evidências detalhadas por campo, sem repetir tentativas completas do OCR no consolidado.

## Distribuição

- [ ] Avaliar pacotes independentes de Homebrew e da instalação manual do Python, incluindo atualização, licenças e assinatura.

## Rodada 3 — Vínculos entre pessoas e histórico documental

Concluir primeiro as etapas 7 a 12 da rodada 2 de capturas e dados técnicos. Depois iniciar a etapa 3.1. As demais entregas podem ser independentes. Usar certidões de casamento como primeiro caso e manter a leitura genérica para os demais documentos. Cada conclusão deve indicar arquivo e página. Preservar a transcrição e sinalizar lacunas sem completar por suposição.

### 3.1 — Vínculo documentado (prioridade alta, complexidade média a alta)

- [ ] Exibir antes de Dados por pessoa um bloco com os cônjuges identificados no mesmo assento, data do casamento, regime de bens, matrícula e nomes anteriores e posteriores por pessoa. Distinguir pais e testemunhas. Não deduzir vínculo por sobrenome ou presença no mesmo arquivo.
- [ ] Reunir vias pelo identificador do assento. Sem matrícula, comparar cartório, livro, folha, termo e pessoas. Sinalizar agrupamentos incertos. Destacar averbações sem presumir estado civil atual.

### 3.2 — Histórico de vias (prioridade alta, complexidade média)

- [ ] Distinguir casamento, registro, emissão e averbação. Buscar emissão também no fechamento e em datas por extenso. Ordenar as vias do mesmo assento e destacar a mais recente confirmada. Manter vias sem data em separado.
- [ ] Informar dias desde a emissão e data de referência. Comparar com limite de dias apenas quando informado pelo usuário ou destinatário. Não marcar a certidão como vencida por padrão.

### 3.3 — Cartório e limpeza de campos (prioridade média, complexidade média)

- [ ] Normalizar ordinais como primeiro, 1º e 1° para comparação. Exigir CNS ou evidência adicional compatível, como município e subdistrito. Não unir cartórios de cidades diferentes. Cabeçalho truncado isolado deve gerar dúvida, sem divergência automática.
- [ ] Vincular CNPJ e contato à serventia quando o contexto identificar o titular. Evitar duplicação em Dados por empresa. Tratar texto colado ao e-mail e resíduos de separadores na filiação sem cortar iniciais legítimas.

### 3.4 — Nome do arquivo (prioridade média, complexidade baixa a média)

- [ ] Comparar datas numéricas e por extenso do nome com a emissão confirmada. Avisar sobre diferença citando ambas. Considerar outras datas do documento antes de alertar. Nunca renomear nem substituir dados automaticamente.

### Testes de aceitação

- [ ] Usar cinco vias fictícias de um assento, duas com emissão apenas no fechamento. Esperar um vínculo, cinco emissões e destaque correto da última. Testar 97 dias com e sem limite de 90 dias.
- [ ] Testar duas datas discrepantes nos nomes (dia e ano), homônimos, averbação posterior, cartórios distintos com mesmo ordinal e documentos sem vínculo. Conferir o consolidado e os individuais em Mac e Windows.
