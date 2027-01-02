# Arquitetura do SamuelOCR

O aplicativo gera Markdown de documentos e imagens. O núcleo em Python
é compartilhado entre macOS e Windows.

| Área | Onde começar |
| --- | --- |
| Contatos e Pix | `core/contatos.py` reconhece telefones brasileiros e compara as chaves com os dados da página. `core/cpfcheck.py` filtra cada ocorrência por contexto e compõe as seções de contato e pagamento. O Inteligente usa a mesma triagem e conserva os blocos por fonte. |
| Leitura comparada | `core/leitura.py` verifica qualidade e cobertura do texto embutido. `core/leituras_imoveis.py` reorganiza campos de IPTU e trechos de matrícula na apresentação e compara versões no lote e sinaliza diferenças de área por campo e página, sem chamar os motores. |
| Guias de IPTU | `core/guias_iptu.py` compara as colunas da transcrição com a conferência cadastral disponível. `core/nomenclatura.py` conserva os campos durante a prévia para distinguir inscrições repetidas e compor o assunto comum. A nomenclatura não calcula o dígito do índice. |
| Matrículas imobiliárias | `core/matricula.py` prepara a leitura de áreas a partir do texto principal e separa o cabeçalho e a descrição do imóvel para formar títulos. A nomenclatura usa uma cópia do texto para cruzar colunas com atos e identificar ficha anexa a escritura. A releitura de referências reaproveita texto, sem chamar o OCR. `core/imoveis.py` mantém as conferências sobre o OCR de origem. |
| Contas de energia | `core/energia.py` interpreta a leitura principal por página. Nomenclatura e organização compartilham os dados do conjunto. O Inteligente associa cada referência à página de origem. |
| Organização opcional | `core/organizar.py` usa as sugestões de `core/nomenclatura.py`. Para cópias, guarda temporariamente uma leitura por extensão e SHA-256. O relatório de `core/inteligente.py` incorpora as leituras sem reconverter. Publica a pasta completa por renomeação exclusiva após verificar os bytes das cópias. Para originais, registra a reversão antes de renomear e exige destino livre no sistema de arquivos. |
| Nomes e prévia dos Markdown | `core/nomenclatura.py` usa o texto convertido e planeja destinos antes da criação exclusiva. `core/cabecalhos.py` pontua candidatos da abertura pela posição, forma e apoio no corpo, separa tipo, assunto e objeto antes de ajustar o comprimento do nome. Consulta termos repetidos sob demanda, cruza subtítulo e cláusula e procura o fecho antes de folhas curtas de assinaturas. `core/titulos_conteudo.py` recebe a leitura principal normalizada após os tipos específicos e monta títulos com vocabulário restrito, cabeçalhos, indicadores de emissão bancária, datas e contagens de controles visíveis, sem chamar OCR ou rede. `core/universal.py` analisa até 3.200 caracteres da abertura quando a classificação anterior falha. Pontua títulos e procura pares de palavras recorrentes em linhas distintas. Também complementa contratos e comprovantes com papéis explícitos. Integrações em `core/inteligente.py`, no fluxo de conversão do Mac e em `windows/launch.py`. |
| Entrada e leitura | `core/engine.py`, `core/leitura.py`, `core/ocr_reading.py` |
| Metadados, privacidade e cronologia de captura | `core/privacidade.py` (diálogo por seleção), `core/metadados.py`, `core/metadados_mac.py` (ImageIO para HEIC no Mac) |
| Listas datadas e alinhamento entre motores | `core/listas_ocr.py` |
| Listas com valores e conferência aritmética por bloco | `core/somatorios.py` sobre as linhas do motor selecionado, após a separação em `core/regioes_ocr.py` |
| Blocos de texto em fotos com folhas sobrepostas e protocolos vizinhos | `core/regioes_ocr.py` após a escolha do motor. Os recortes físicos anteriores continuam em `core/separacao.py` |
| Orientação, qualidade e revisão | `core/orientacao.py`, `core/quality.py`, `core/review.py` |
| Falhas por entrada | `core/lote.py` verifica sinalizadores locais antes da abertura e do cálculo do hash. Os dois modos reutilizam os resultados temporários. Se o provedor omitir os sinalizadores ou alterar o estado entre consulta e abertura, a leitura ainda pode falhar. |
| Consolidação | `core/inteligente.py`, `core/cruzamento.py`, `core/vinculos.py` |
| Registro civil e datas | `core/registro_civil.py`, `core/validade.py` |
| Referências imobiliárias | `core/origem_imovel.py`, `core/cnm.py`, `core/imoveis.py` |
| CNH | `core/modelo_cnh.py`, `core/cnhcheck.py`, `core/resumo_cnh.py` |
| Identificadores | `core/cpfcheck.py`, `core/cnpjcheck.py`, `core/cnm.py` |
| Classificação, recortes veiculares, RENAVAM, VIN e placas | `core/veiculos.py`, `core/campos_veiculares.py`, `core/renavam.py`, `core/vin.py`, `core/placas.py` |
| Número do CRV, códigos de segurança e motor | `core/identificadores_veiculares.py` |
| Releitura de nomes e razões sociais com posição e confiança do OCR | `core/nomes_veiculares.py` |
| Papéis no formulário, veículos por perfil e coincidências de sobrenomes | `core/vinculos_veiculares.py` |
| Qualidade e comparação de recortes veiculares | `core/evidencia_veicular.py` |
| Capturas | `core/rede.py`, `core/tabelas.py`, `core/sobreposicao.py`, `core/cronologia.py` |
| Integrações | `macos/` para Finder e Vision, `windows/` e `explorer/` para Windows |
| Versão e pacotes | `core/versao.py`, `build.py`, `.github/workflows/build.yml` |

Ao comparar Vision e Tesseract, mantenha a origem das leituras. No consolidado,
separe os dados por pessoa ou entidade e destaque divergências sem repetir
toda a transcrição bruta. Consulte o [padrão](docs/Padrao-Markdown-Inteligente.md)
e os [guias de cálculo](docs/Calculos/README.md).
