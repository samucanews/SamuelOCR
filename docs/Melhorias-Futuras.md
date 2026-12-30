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

- [ ] 4.1 Reconhecer CRV e CRLV em papel, CRLV-e, ATPV-e e recibos de transferência. Identificar o modelo por rótulos e disposição dos campos.
- [ ] 4.2 RENAVAM — conferir a regra de módulo 11 e os formatos históricos. Preservar zeros iniciais e a leitura original.
- [ ] 4.3 Chassi/VIN — verificar estrutura, ano-modelo e aplicabilidade do dígito na posição 9. Evitar exigir esse dígito universalmente.
- [ ] 4.4 Placas antigas e Mercosul — distinguir placa atual, anterior e UF. Sinalizar confusões entre letras e números.
- [ ] 4.5 Separar número do CRV, código de segurança e motor pela posição e pelos rótulos. Distinguir formato de cálculo.
- [ ] 4.6 Documentos antigos — comparar recortes locais, contraste e correção de perspectiva em impressos desbotados com fundos de segurança.
- [ ] 4.7 Markdown Inteligente — cruzar veículos, proprietários anteriores e atuais, compradores e vendedores com fonte por campo. Preservar divergências.
- [ ] 4.8 Testar fotos, cópias e PDFs digitais no Mac e Windows. Medir erros sem aviso, alertas indevidos e regressões em documentos gerais.
