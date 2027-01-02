# Histórico de alterações do SamuelOCR

As mudanças estão agrupadas por versão publicada, da mais recente para a mais antiga. Cada entrada reúne também as melhorias intermediárias incluídas no pacote.

[Baixar versões](https://github.com/samucanews/SamuelOCR/releases) · [Guia de uso](README.md)

## Ainda não publicado — 4.1.0-alpha.50

- Contas de energia podem trazer distribuidora, mês de referência, endereço e unidade nos títulos dos arquivos e da pasta. O Markdown Inteligente relaciona os dados a cada página, inclusive em PDFs com várias contas.

## Ainda não publicado — 4.1.0-alpha.49

- **Criar cópias** vem selecionado na confirmação. **Voltar à prévia** continua disponível logo abaixo. A criação bem-sucedida termina sem telas extras. Se o lote falhar, o organizador mostra um único aviso.

## Ainda não publicado — 4.1.0-alpha.48

- A ação **Organizar arquivos** mostra a nova pasta, as cópias renomeadas e o nome do único Markdown Inteligente. O relatório reaproveita a leitura da prévia e inclui a auditoria no próprio arquivo.
- A pasta só aparece com o nome aprovado após a gravação completa. Renomear originais e desfazer continuam na pasta de origem.

## Ainda não publicado — 4.1.0-alpha.47

- A conferência separa contatos telefônicos e chaves Pix numéricas antes de calcular os dígitos de CPF. Campos explícitos de CPF continuam na conferência.
- O Markdown individual e o Inteligente mostram o DDD e indicam se a chave coincide com um contato ou CPF na mesma página. Quando há conflito, pedem conferência. A transcrição original continua disponível.

## Em desenvolvimento — até a Alpha 46

Esta etapa reúne melhorias de leitura de fotos, manuscritos e documentos imobiliários, organização opcional dos originais e sugestões de nomes para arquivos, consolidados e pastas. A [conferência após a instalação](docs/Testes-Aleatorios/TA-018.md) cobre os dois lotes de controle no macOS. A duração total no Finder e a validação visual no Windows continuam pendentes.

## Ainda não publicado — 4.1.0-alpha.46

- A certidão de escritura ganha prioridade sobre custas. A prévia permite recuperar números de matrícula corroborados pelo CNM e avisa sobre o uso de leitura alternativa.
- O IPTU aceita colunas adicionais e pode indicar o município emissor. Lotes mistos podem listar os tipos na pasta e no consolidado. A prévia reaproveita títulos na troca de nível.

## Ainda não publicado — 4.1.0-alpha.45

- Os títulos de IPTU aproveitam a conferência cadastral e separam índice, lançamento e número da guia nas tabelas reconhecidas. A prévia distingue dados ausentes de divergências.
- O lote pode diferenciar guias da mesma inscrição e reunir exercício e endereço compartilhados na pasta e no consolidado. Trocar de nível reutiliza os dados das guias.

## Ainda não publicado — 4.1.0-alpha.44

- A pasta do Markdown Inteligente mostra o assunto do arquivo 00 entre o prefixo e a data e hora. O nome aparece na prévia existente. Conversões repetidas ganham um sufixo para preservar pastas anteriores.
- Títulos em uma linha com “com” e “sem” podem compartilhar o mesmo assunto no lote, preservando as diferenças no detalhado.

## Ainda não publicado — 4.1.0-alpha.43

- A sugestão de nome recompõe trechos do cabeçalho, separa marcadores de logotipo e confronta títulos especializados com a leitura geral para conservar qualificadores e negações.
- O consolidado com várias fontes recebe uma sugestão na mesma prévia dos individuais. O prefixo 00 e a pasta com data e hora continuam iguais.

## Ainda não publicado — 4.1.0-alpha.42

- Nomenclatura por assunto, títulos inéditos e campos identificados na leitura local. Nomes de pessoas e empresas podem aparecer na prévia. A validade da CNH tem preferência sobre a emissão.
- Nas fotos selecionadas diretamente, a janela controla somente o GPS. Autoria e software passam a integrar as duas opções quando disponíveis.

## Ainda não publicado — 4.1.0-alpha.41

- A nomenclatura aproveita subtítulos, modelos técnicos repetidos e datas explícitas de edição. Uma garantia posterior permite manter detalhes confirmados na abertura. Capas de várias páginas podem fornecer títulos compostos por termos públicos.

## Ainda não publicado — 4.1.0-alpha.40

- Títulos longos priorizam o assunto. O nome detalhado pode incluir uma referência ao objeto confirmada no texto. A data de encerramento pode aparecer antes das páginas de assinaturas.

## Ainda não publicado — 4.1.0-alpha.39

- A sugestão de nomes avalia os títulos no início do documento, junta linhas complementares e considera o assunto recorrente. Menções a documentos pessoais no corpo perdem prioridade. O nível detalhado pode aproveitar uma data de emissão ou de encerramento.

## Ainda não publicado — 4.1.0-alpha.38

- Títulos para comprovantes, publicações, comentários, avisos de rede social e outros cabeçalhos reconhecidos. O nome pode indicar o formato quando o assunto é incerto.

## Ainda não publicado — 4.1.0-alpha.37

- A conversão individual e o Markdown Inteligente pulam arquivos marcados como indisponíveis, explicam as falhas por entrada e permitem repetir só os pendentes antes da prévia.

## Ainda não publicado — 4.1.0-alpha.36

- Os três níveis de nomenclatura usam descrições gerais para documentos e fotos. As regras de geração dos nomes continuam iguais.

## Ainda não publicado — 4.1.0-alpha.35

- Novas sugestões locais de nome combinam títulos curtos, estrutura de listas e tabelas e contagens. Telas de apostas com evidências suficientes podem incluir modalidade, concurso e quantidade sem expor as dezenas.
- A prévia também permite nomear um relatório Inteligente de uma única entrada quando a nova regra reconhece o conteúdo. Cancelar preserva as entradas e evita criar a pasta de saída.

## Ainda não publicado — 4.1.0-alpha.34

- Em matrículas, o Markdown individual e o Inteligente mostram a página e os valores divergentes quando as leituras indicam áreas diferentes para o mesmo campo.
- A prévia distingue o registro anterior na coluna de origem e recupera números com pontuação duplicada quando o cabeçalho e outro ato os confirmam. Fichas antigas podem ganhar lote, quadra, bairro ou endereço no título.

## Ainda não publicado — 4.1.0-alpha.33

- A sugestão de nome reconhece mais fichas de imóveis com registros em colunas, protocolos, lotes, quadras e coberturas. Escrituras com matrícula anexa podem receber um título combinado.
- A conferência local de endereço recupera o município em referências com erros de leitura quando número, rua, porta e apartamento coincidem. A transcrição bruta permanece intacta.

## Ainda não publicado — 4.1.0-alpha.32

- PDFs com boa cobertura de texto podem dispensar o OCR da imagem de fundo. O aviso identifica a página.
- Matrículas ganham recomposição de descrições com colunas misturadas, redução de trechos repetidos e comparação de versões no Markdown Inteligente.
- O IPTU aceita inscrição dentro do bloco do imóvel e endereço com rótulo dividido em duas linhas.

## Ainda não publicado — 4.1.0-alpha.31

- A nomenclatura reconhece matrícula seguida de ficha, espaços entre os dígitos e remissões explícitas ao mesmo imóvel. Em caso de dúvida no endereço, a prévia pode mostrar só o número confirmado.
- O IPTU admite inscrição ou índice cadastral, exercício e endereço do imóvel. Os três níveis valem para Markdown individual, Inteligente e organização opcional.

## Ainda não publicado — 4.1.0-alpha.30

- A leitura normalizada das matrículas recompõe termos partidos entre linhas e acentua remissões, rótulos e níveis. O Markdown individual e o Inteligente usam as mesmas regras.
- Unidades de área prováveis recebem aviso. Medidas com sinais de dígitos ou separadores ilegíveis permanecem como lidas para conferência. A transcrição bruta continua disponível.

## Ainda não publicado — 4.1.0-alpha.29

- Matrículas recebem correções contextuais de acentuação na leitura normalizada. A auditoria conserva a grafia do OCR.
- A prévia reconhece números em caixa separada confirmados pelos atos, diferencia lote e quadra de casa e sinaliza omissões. A organização de cópias usa as mesmas regras.

## Ainda não publicado — 4.1.0-alpha.28

- Matrículas ganham leitura com áreas em m² e indicação de unidades prováveis. A transcrição bruta permanece disponível para auditoria.
- O nível Descritivo pode incluir o número atual. O Detalhado também pode incluir o endereço do imóvel e permite títulos de até 120 caracteres. As mesmas sugestões valem para a organização opcional.

## Ainda não publicado — 4.1.0-alpha.27

- Nova ação independente para organizar arquivos, com cópia como primeira opção, edição de títulos, remoção de itens da seleção e renomeação reversível por arquivo. Os conversores de Markdown continuam preservando os originais.

## Ainda não publicado — 4.1.0-alpha.26

- A conversão individual e o Markdown Inteligente em lote oferecem nomes curtos por conteúdo, com prévia, opção discreta, controle de dados pessoais e proteção contra sobrescrita. A escolha usa o texto já lido e preserva os arquivos originais.

## Ainda não publicado — 4.1.0-alpha.25

- Fotos de listas podem ganhar uma tabela de identificações e valores por linha. O SamuelOCR compara as parcelas com o total lido e sinaliza linhas incertas, sem alterar a transcrição.
- O Markdown Inteligente informa o resultado por arquivo e página. Somas divergentes ou inconclusivas e identificações incertas entram nas pendências de conferência.

## Ainda não publicado — 4.1.0-alpha.24

- Uma placa no formato esperado pode ser relida quando o campo tem baixa confiança. As alternativas divergentes ficam disponíveis para conferência no individual e no Inteligente. Cada campo admite até duas tentativas locais.
- Em fotos de autorizações de transferência com a margem esquerda cortada na leitura, o SamuelOCR pode recuperar o cabeçalho impresso de outra leitura da mesma imagem. A transcrição inicial permanece na auditoria. Confira os dados manuscritos no original.

## Ainda não publicado — 4.1.0-alpha.23

- O Markdown individual e o Inteligente podem separar dois protocolos de depósito na mesma foto. A comparação por lado ignora zeros iniciais em datas equivalentes e mantém alertas de prazos diferentes.
- Em fotos de comprovante inclinado sobre outro papel ou lista sobre texto impresso de lado, o SamuelOCR agrupa os trechos pela posição já obtida no OCR. A leitura original continua disponível para conferência.

## Ainda não publicado — 4.1.0-alpha.22

- Em fotos de cálculos manuscritos, o SamuelOCR pode dar preferência a uma sequência de valores anotados quando a leitura inicial contém muitos fragmentos curtos de baixa confiança. A escolha reaproveita o OCR e mantém as alternativas para conferência.

## Ainda não publicado — 4.1.0-alpha.21

- A janela [Privacidade das fotos](README.md#privacidade-das-fotos) pergunta uma vez por seleção se deve incluir GPS exato, autoria e software. O padrão continua a omitir esses dados.
- A escolha vale para converter, copiar ou criar o Markdown Inteligente. Cancelar interrompe a ação antes do OCR e preserva a área de transferência.

## Ainda não publicado — 4.1.0-alpha.20

- O individual separa os dados do arquivo da transcrição. Fotos podem trazer captura, fuso, equipamento e ajustes. PDF, DOCX, XLSX e PPTX podem trazer datas internas.
- O Inteligente ordena as capturas, separa os horários sem fuso e indica fotos sem data. Reutiliza a leitura individual.
- GPS, autoria, título interno, programa e horários do sistema ficam desativados por padrão. [Como escolher os campos](README.md#metadados-e-privacidade).
- Para reduzir o tempo de gravação, fotos podem usar um PNG temporário maior, sem compressão e sem alterar os pixels.

## Ainda não publicado — 4.1.0-alpha.19

- Em listas com datas e mais duas colunas, a escolha da leitura leva em conta quantas linhas preservam os três campos. Um livro aberto pode gerar uma tabela para cada lado.
- A leitura reaproveita os motores disponíveis. Mostra a origem das linhas complementares e destaca grafias alternativas e datas em dúvida por região e linha no individual e no Inteligente.

## Ainda não publicado — 4.1.0-alpha.18

- O Markdown Inteligente indica onde conferir linhas de baixa confiança por arquivo, página, imagem e motor. Esses avisos ficam separados das divergências e pendências.
- Em fotos de lado ou de cabeça para baixo, o SamuelOCR usa a posição das linhas para ajustar a orientação da cópia de leitura. O original é preservado. A análise reutiliza o OCR disponível e evita transcrever a imagem nas quatro posições.

## Ainda não publicado — 4.1.0-alpha.17

- Relê nomes e razões sociais com grafia incerta e mostra alternativas repetidas ao lado da leitura original.
- Separa vínculos documentais parciais de arquivos sem vínculo. Destaca o CPF alternativo preferencial pelo cálculo sem associá-lo automaticamente a uma pessoa.
- Avisa quando há grafias divergentes e quando uma placa com formato compatível acompanha uma leitura fora do padrão.

## Ainda não publicado — 4.1.0-alpha.16

- Distingue proprietário indicado, proprietário anterior, comprador e vendedor com referências à página e às linhas da transcrição.
- Reúne veículos por CPF ou CNPJ no Markdown Inteligente. Mantém nomes com CPF divergente no recorte para conferência e sinaliza identificadores veiculares repetidos ou incompatíveis.
- Mostra sobrenomes simples e compostos em comum entre arquivos, preservando os perfis separados.

## Ainda não publicado — 4.1.0-alpha.15

- Identifica possíveis fragmentos veiculares quando faltam os títulos e há campos suficientes na mesma página.
- Relê a linha inferior de números sobrepostos e testa filtros de cor e recortes menores em campos de motor atravessados por assinaturas ou carimbos.
- Ordena candidatos de placas e identificadores auxiliares pela qualidade do recorte, repetição e concordância entre mecanismos. Resume alternativas mais fracas e preserva a auditoria individual e os alertas.
- Avisa quando leituras da potência em CV divergem.

## Ainda não publicado — 4.1.0-alpha.14

- Separa número do CRV, códigos de segurança e motor por página nos dois relatórios. Indica campos mascarados, leituras parciais e divergências. Mantém os códigos completos na auditoria individual.
- Tenta reler os campos por recortes locais, inclusive em cabeçalhos sobrepostos de CRV em papel.
- Evita atribuir códigos de segurança ao RENAVAM ausente e confundir números de motor com CPF ou CNPJ.

## Ainda não publicado — 4.1.0-alpha.13

- Distingue placas antigas e Mercosul em formulários veiculares. Separa os campos atual e anterior e indica a UF quando legível.
- Relê regiões da imagem quando há dúvida. Os dois relatórios destacam coincidências e posições divergentes sem substituir a transcrição.

## Ainda não publicado — 4.1.0-alpha.12

- Reconhece a sigla do órgão e a UF após o título veicular quando os campos próximos confirmam o modelo.
- Confere o chassi e o ano-modelo nos dois relatórios. Calcula a posição 9 somente com referência explícita à regra americana.
- Tenta reler o chassi em recortes locais e preserva as leituras conflitantes para conferência.

## Ainda não publicado — 4.1.0-alpha.11

- Reconhece títulos veiculares precedidos por DENATRAN, SENATRAN ou DETRAN, inclusive com UF, quando os campos próximos sustentam a classificação.
- Os relatórios individual e consolidado indicam campos de CPF e RENAVAM sem leitura confiável. O aplicativo tenta reler os campos em recortes com contraste ajustado, preserva a transcrição e identifica os candidatos para conferência.

## Ainda não publicado — 4.1.0-alpha.10

- Reconhece o CRLV-e quando o OCR junta o título eletrônico a rótulos conhecidos da coluna vizinha.
- Evita sugerir como CPF as repetições de RENAVAM ou código de segurança identificados na mesma página. Mantém os CPFs explícitos e as leituras originais.
- Identifica rótulos de segurança veiculares e evita interpretar o código como domínio e porta de rede.

## Ainda não publicado — 4.1.0-alpha.9

- Os dois Markdown mostram a origem das leituras de RENAVAM, conferem o dígito dos formatos de 9 e 11 algarismos e apontam diferenças sem substituir o texto. O consolidado sinaliza coincidências matematicamente compatíveis.
- O detector de CPF desconsidera ocorrências reconhecidas como RENAVAM ou grupos de pagamento da guia junto ao documento veicular.

## Ainda não publicado — 4.1.0-alpha.8

- Corrige a ausência de `veiculos.py` na instalação da Alpha 7 para macOS, que impedia a conversão pelo Finder. O instalador copia e confere todos os módulos do pacote e executa os testes na pasta de destino.

## Ainda não publicado — 4.1.0-alpha.7

- O Markdown individual e o Inteligente indicam a página, o modelo provável e os rótulos encontrados em CRV e CRLV de padrão impresso, CRLV-e, ATPV-e e recibos de transferência. Casos ambíguos permanecem na leitura geral.

## Ainda não publicado — 4.1.0-alpha.6

- O Markdown Inteligente sinaliza uma diferença de um algarismo entre dois CPFs associados ao mesmo nome completo em documentos distintos. Mostra a posição, as fontes e o resultado de cada cálculo. Mantém as leituras originais e pede conferência de possíveis homônimos.
- O Markdown individual e o consolidado identificam o município emissor em cabeçalhos de prefeitura, inclusive quando há uma sigla da guia entre linhas. O endereço do contribuinte fica separado. O cálculo do DV municipal continua pendente.

## Ainda não publicado — 4.1.0-alpha.5

- O Markdown individual distingue livro e folha de notas, matrícula atual e registro anterior. Indica quando a informação veio de uma leitura alternativa e separa a data do ato da possível emissão da certidão em formatos reconhecidos.
- O Markdown Inteligente compara a referência citada em escrituras de diferentes naturezas com o quadro de registro anterior. Números iguais em livros diferentes permanecem separados. O relatório cita as páginas e pede revisão de ofícios incertos, candidatos concorrentes e diferenças na numeração da guia de IPTU.

## Ainda não publicado — 4.1.0-alpha.4

- O SamuelOCR compara o campo de matrícula de fichas tabulares com o CNM e informa quando o número depende de uma leitura alternativa.
- O Markdown Inteligente relaciona a ficha à escritura pelo número de matrícula, registro de imóveis e município. Mostra as duas fontes e pede conferência quando há mais de um CNM candidato.

## Ainda não publicado — 4.1.0-alpha.3

- O Markdown Inteligente mostra e conta o conflito entre o CNM e a matrícula ou o livro do cabeçalho na mesma página. O aviso cita a fonte e os valores divergentes. O Markdown individual também sinaliza o conflito no início.
- Os pacotes, os instaladores e os rodapés seguem o [novo padrão de versão](VERSIONAMENTO.md). O consolidado continua reconhecendo documentos com o rodapé anterior.

## [4.1-alpha.2.6.30](https://github.com/samucanews/SamuelOCR/releases/tag/v4.1-alpha.2.6.30) — 30/12/2026

### Certidões e vínculos entre pessoas

- **Vínculos documentados.** O Markdown Inteligente reúne vias do mesmo assento e apresenta os cônjuges, as fontes e as menções a averbações. Sem matrícula, sinaliza coincidências para revisão.
- **Histórico das vias.** O relatório distingue casamento, registro, emissão e averbação. Destaca a emissão confirmada mais recente e separa as vias sem data. Só compara a idade da certidão com um prazo quando ele é informado.
- **Identificação do cartório.** A comparação reconhece grafias como “primeiro” e “1º” e exige evidências adicionais para reunir serventias. Contatos e CNPJ identificados como pertencentes ao cartório ficam junto aos dados dele.
- **Datas no nome do arquivo.** O Markdown individual e o consolidado avisam quando a data do nome diverge da emissão identificada. O aviso preserva as duas datas e o nome original.

## [4.1-alpha.2.6.25](https://github.com/samucanews/SamuelOCR/releases/tag/v4.1-alpha.2.6.25) — 30/12/2026

### Capturas de tela e tabelas

- O reconhecimento associa domínios, endereços de rede e horários às respectivas linhas, inclusive em capturas com fundo escuro.
- O consolidado organiza eventos em ordem cronológica, identifica sobreposições entre capturas e separa registros sem posição temporal segura.
- Avisos repetidos são agrupados por campo e linha. As alternativas e as fontes continuam disponíveis para conferência.

### Melhorias intermediárias incluídas no pacote

- **4.1-alpha.2.6.19** — comparação das leituras de OCR por campo e por linha, com indicação de confiança e divergências entre grafias semelhantes.
- **4.1-alpha.2.6.13** — revisão dos resumos de CNH, das observações e das datas de validade. O consolidado organiza perfis e mantém referências aos arquivos individuais para auditoria.
- **4.1-alpha.2** — leitura de PDFs e imagens dentro de ZIPs, com indicação de itens pendentes. O cruzamento passou a reunir dados complementares de pessoas, empresas, registros civis e imóveis.
- **Windows** — correção das quebras de linha no Markdown individual e no texto copiado.

## [4.1 Alpha 1](https://github.com/samucanews/SamuelOCR/releases/tag/v4.1.0-alpha.1) — 29/12/2026

- A ação **Criar Markdown Inteligente** chegou ao Finder e ao Explorador do Windows. Ela reúne a análise do lote em um relatório, indica coincidências e divergências entre documentos e preserva as conversões individuais.
