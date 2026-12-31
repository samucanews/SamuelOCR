# Registro imobiliário histórico no SamuelOCR

**Etapa 2.3 · 4.1.0-alpha.5 · implementação local**

A análise está em [origem_imovel.py](../core/origem_imovel.py). Os [testes de regressão](../tests/test_origem_imovel.py) usam números fictícios. A classificação parte do título e das referências documentais, sem uma lista fechada de naturezas de escritura.

### Cobertura e limites da Alpha 5

- O OCR aproveita as posições relativas de matrícula, imóvel, data e registro anterior. Preserva a leitura da coluna em uma alternativa separada. O módulo também examina texto rotulado e linhas de tabelas em Markdown antigo. Quadros incompletos podem precisar de nova leitura.
- A comparação com uma ficha exige CNM único na leitura principal, com livro 2 e dígitos compatíveis. O relatório não reconstrói um CNM ausente. Mostra a referência da escritura mesmo sem ficha comparável.
- O número e o livro com volume precisam coincidir. Evidências contraditórias suspendem o vínculo. Se faltar a identificação segura da serventia, a coincidência adicional do endereço, lote e quadra pode produzir uma hipótese para revisão. O número do ofício atual não preenche lacunas do anterior.
- Datas precisam de contexto reconhecível. A leitura de datas extensas é parcial. A diferença de número na guia vai para pendências, pois pode ser endereço de correspondência. Não se presume alteração da numeração.
- As regras usam as tentativas de OCR existentes. A releitura automática de recortes incertos, a interpretação de cada ato e a reconstrução de cadeias longas continuam fora desta entrega. O roteiro a seguir descreve também o desenho desejado para ampliar a cobertura.

A primeira entrega busca responder a duas perguntas. Que número identifica a ficha apresentada? Qual registro anterior ela cita? A resposta precisa continuar verificável quando a pessoa recebe somente o Markdown.

## Por que priorizar agora

Na revisão da Alpha 4, os dois CNMs foram lidos e os dígitos conferiram. A transcrição continha a referência histórica, mas o consolidado não explicou a relação entre os documentos. O relatório de atos também perdeu registros em colunas. Um contador zerado podia ser interpretado como conferência completa.

A Alpha 4 já evita algumas associações indevidas quando cruza uma escritura com uma matrícula explícita. Preservar essa proteção. O caso novo exige representar um **registro anterior citado pela matrícula**, inclusive quando a certidão histórica não acompanha o lote. Tratar a base de conhecimento como roteiro de hipóteses e testes. Uma informação presente apenas em anotações externas não entra como fato extraído do documento.

## Exemplo de saída desejada

Todos os dados abaixo são fictícios. Os números são diferentes dos usados na revisão.

> **Conferência imobiliária — duas fichas distintas**
>
> - **Arquivo 01, p. 1 · Certidão de escritura.** Livro notarial 82-D, folha 17. Cita o registro 8.431, Livro 3-K, do 6º Registro de Imóveis. Tipo provável de origem — transcrição histórica.
> - **Arquivo 03, p. 1 · Matrícula 8.431, Livro 2.** Rua das Águas, lote 5. Manter em separado. O número coincide com a referência do arquivo 01, mas o livro e a descrição divergem.
> - **Arquivo 04, p. 1 · Matrícula 52.607, Livro 2.** Rua do Bosque, lote 9. O quadro “Registro anterior” cita 8.431, Livro 3-K, folha 74, do mesmo registro de imóveis. A referência coincide com a da escritura. A folha foi lida apenas na ficha.
> - **Arquivo 02, p. 1 · IPTU.** Rua do Bosque, nº 344. A escritura e a ficha indicam nº 314. Conferir a numeração. A associação da guia é possível, sem confirmação de renumeração.
> - **Limite.** A certidão do registro anterior não consta do lote. A ficha documenta a referência de origem. O teor integral do registro anterior permanece sem conferência.

A coincidência numérica entre fichas distintas gera uma nota de separação. A diferença de endereço vai para revisão com as duas fontes. Não somar a mesma ocorrência ao total de divergências e ao de pendências.

## 2.3 — Escopo da primeira entrega

### 1. Ler o documento por campos

- Em `core/engine.py`, aproveitar posição e linhas já disponíveis em Apple Vision e Tesseract. Procurar os rótulos de matrícula, imóvel, registro anterior e livro. Com âncoras reconhecidas, separar as colunas antes de interpretar os números. Reservar OCR de recortes para campos ambíguos. Não usar coordenadas fixas de uma ficha.
- Em `core/cnm.py`, comparar o CNM somente com o campo de matrícula atual. Preservar o DV como resultado separado. Um número à direita, próximo de “Registro anterior”, pode pertencer à origem. Se faltar posição, buscar blocos rotulados nas alternativas de OCR. Se a coluna não puder ser determinada, registrar a dúvida e preservar o texto.
- Separar o livro e a folha do tabelionato de notas dos dados do registro de imóveis mencionado no corpo da escritura. Preservar sufixos, frente, verso, zeros e grafia literal. A data de emissão da certidão não determina a época do ato reproduzido.

### 2. Representar cada referência com a origem da leitura

Usar uma estrutura Python compartilhada entre Mac e Windows. Cada valor deve conter texto original, valor para comparação, arquivo, página, trecho ou região, motor e indicação de leitura principal ou alternativa. Campos ausentes ficam vazios, sem completar por hipótese.

| Objeto | Campos para comparação |
| --- | --- |
| Título notarial | Tabelionato, município, livro, folha, data e natureza do ato |
| Referência imobiliária | Serventia, município/UF, tipo, livro, volume, número e folha quando disponível |
| Matrícula | CNM quando presente, matrícula local, livro e registro de imóveis |
| Imóvel descrito | Logradouro, número, bairro, lote, quadra e unidade, por fonte |
| Relação | Cita, tem como registro anterior ou corresponde possivelmente, com motivo e fontes |

Não concatenar campos ausentes para criar uma chave comum. Separar CNS, ordinal da serventia e CNM. Conservar “desta comarca” como referência contextual quando o município não estiver demonstrado.

### 3. Relacionar com cautela

1. Em `core/imoveis.py`, extrair a referência histórica de expressões como “registrado sob o nº …, livro …”. Reconhecer o volume sem transformar automaticamente todo Livro 3 em transcrição. Preservar o tipo indeterminado quando faltar contexto.
2. Em `core/cnm.py`, estender `PropertyLinks` com relações entre referências distintas. Uma matrícula pode apontar para um registro anterior de outra serventia. Exigir indicação explícita para esse vínculo. Não unir por número, nome, CPF, endereço ou cartório isolado.
3. Comparar a origem citada na escritura com o quadro de registro anterior. Exigir número, livro e volume compatíveis, serventia identificável e ausência de conflito nos campos comuns. Usar lote, quadra, logradouro e dados do título como apoio. Se houver dois candidatos plausíveis, mostrar ambos para conferência.
4. Em `core/review.py`, exibir a ficha e sua origem em linhas separadas. Em `core/inteligente.py`, mostrar as ligações e exclusões antes da auditoria, citar arquivo e página por campo e distinguir “não comparado” de “compatível”. Reaproveitar Markdown antigo quando trouxer evidência suficiente. Pedir nova leitura quando faltar a posição indispensável.
5. O IPTU fornece uma referência cadastral. Preservar números de porta diferentes e distinguir contribuinte de proprietário. Se o cabeçalho da guia não identificar com segurança o endereço do imóvel, manter a finalidade do endereço em aberto.

## Testes de aceitação

| Teste fictício | Critério para aprovar |
| --- | --- |
| Mesmo número, mesmo ofício, Livro 3-K e Livro 2 | Duas referências distintas, nenhuma fusão e justificativa visível |
| Matrícula com registro anterior na coluna direita | CNM comparado só à matrícula atual. Número, volume e folha da origem recuperados com fonte |
| Escritura e ficha sem certidão da transcrição | Mostrar a referência comum sem inventar teor, data de encerramento ou ato da certidão ausente |
| Retirar o quadro anterior, trocar a serventia ou incluir segundo candidato | Suspender o vínculo automático e indicar o que faltou ou divergiu |
| OCR alternativo com letra, dígito ou coluna em dúvida | Exibir alternativas. Não escolher somente porque um DV confere |
| IPTU com outro número de porta | Uma pendência com dois valores. Nenhuma renumeração presumida |
| Ficha repetida, ordem invertida ou documento alheio ao lote | Mesmo resultado substantivo, sem duplicar contagem e sem perder a leitura geral |

Criar casos sintéticos em `tests/test_cnm.py` e nos testes de lote. Conferir individual, consolidado e totais. Repetir com PDFs e fotos locais, separando testes de texto de testes de OCR. Medir fusões incorretas, origens atribuídas à coluna errada, alertas indevidos e omissões. Exigir zero fusões incorretas no conjunto de regressão. Verificar os dois sistemas antes de publicar.

## Depois da primeira entrega

- **2.4 — Atos e histórico.** Reconhecer R1, R-1, R.1 e AV em colunas ou linhas, inclusive continuações no verso. Distinguir número do ato, protocolo, título, abertura, averbação e emissão. Separar lote original e alterações posteriores. Não usar a data do encerramento para datar a matrícula sucessora.
- **2.5 — Pessoas, direitos e restrições.** Relacionar doação, nua-propriedade e usufruto aos respectivos atos. Exibir restrição e eventual cancelamento com fonte, data e cobertura da certidão. A ausência de baixa no material não permite afirmar situação atual. Não recomendar novo registro por ausência de um ato na origem. Preservar CPFs divergentes sem divulgar dados completos nos alertas.
- **Frentes próprias.** Manter moedas históricas e valores por finalidade, processos legados, pesquisas municipais e validações externas no planejamento. Não enviar documentos a serviços externos, protocolar pedidos ou gerar cobranças.

## Referências para validar as regras

O Livro 3 histórico de transcrição das transmissões e o Livro 3 de Registro Auxiliar têm funções distintas. Conferir o regime do documento antes de classificar. Ver [Decreto 4.857/1939, texto histórico](https://www2.camara.leg.br/legin/fed/decret/1930-1939/decreto-4857-9-novembro-1939-362396-publicacaooriginal-1-pe.html) e [Lei 6.015/1973, arts. 173 a 178](https://www.planalto.gov.br/ccivil_03/leis/l6015compilada.htm).

Consultar também o [guia do CNM](Calculos/Guia-CNM-CNJ.md), o [padrão do consolidado](Padrao-Markdown-Inteligente.md) e o [planejamento](Melhorias-Futuras.md). As regras propostas apoiam a conferência documental e não certificam titularidade, autenticidade ou disponibilidade do imóvel.
