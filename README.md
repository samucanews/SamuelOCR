# SamuelOCR

Transforme fotos, PDFs e outros documentos em **arquivos Markdown** pelo Finder ou pelo Explorador do Windows. O reconhecimento de texto (OCR) funciona no computador, inclusive sem internet após a instalação.

[Baixar para macOS ou Windows](https://github.com/samucanews/SamuelOCR/releases) · [Histórico de alterações](CHANGELOG.md) · [Documentação técnica](ARQUITETURA.md)

Esta página descreve a versão em desenvolvimento na `main`. Os instaladores disponíveis em Releases podem ser anteriores. Consulte o [estado dos testes](STATUS.md) e as [instruções para gerar o pacote local](DESENVOLVIMENTO.md).

## Escolha o que fazer com os arquivos

| Se você quer… | Escolha | O que acontece |
| --- | --- | --- |
| Guardar uma transcrição | **Converter para Markdown** | Salva um arquivo `.md` ao lado do original. Se o nome já existir, numera a nova cópia. |
| Colar o texto em outro aplicativo | **Copiar como Markdown** | Substitui o conteúdo da área de transferência pelo texto convertido. |
| Conferir dados de um ou mais documentos | **Criar Markdown Inteligente** | Organiza os dados por fonte e destaca campos que precisam de revisão. Em lote, também gera os arquivos individuais. |
| Criar cópias ou mudar nomes | **Organizar arquivos com SamuelOCR** | Mostra a prévia e pede confirmação. Permite desfazer renomeações. |

As ações de Markdown preservam os originais. Você pode ler o Markdown em um editor de texto ou usá-lo com um assistente de IA de sua escolha. A conversão dispensa conta em serviços de IA.

## Quando parte da seleção não abre

Em **Converter para Markdown** e **Criar Markdown Inteligente**, o SamuelOCR consulta o estado de cada arquivo. Se o sistema indicar que está apenas na nuvem, o programa pula a entrada sem pedir o download.

A janela mostra quantos arquivos foram processados e lista os pendentes com o motivo. Para recuperá-los, deixe a janela aberta, disponibilize os arquivos off-line no Finder ou no Explorador e aguarde a sincronização. Escolha **Tentar novamente só os pendentes**. O programa reaproveita os resultados válidos sem repetir o OCR.

Você também pode continuar com os disponíveis. O Inteligente registra as falhas no índice e preserva a numeração da seleção. Se nenhum arquivo abrir, a conversão comum não grava documentos e o Inteligente pode salvar só o relatório de falhas. Cancelar antes da gravação descarta os resultados temporários. Depois de encerrar a ação, selecione apenas os pendentes para outra conversão.

## Nomes dos Markdown

Em **Converter para Markdown** ou em **Criar Markdown Inteligente** com várias entradas, escolha uma opção após a leitura e confira a prévia. Você pode mudar de opção sem repetir o OCR ou cancelar antes de gravar. Com uma única entrada, o Inteligente mantém apenas o consolidado. Quando a regra geral reconhece o assunto ou a estrutura, você também pode escolher o nome desse relatório na prévia. A ação de copiar continua sem diálogo de nomes.

| Opção e informação usada quando disponível | Exemplo fictício |
| --- | --- |
| Discreto (padrão) — tipo ou assunto principal | `CNH - 001.md` ou `Bilhete de Natal.md` |
| Descritivo — inclui a identificação principal | `CNH - Ana Silva.md` |
| Detalhado — inclui mais dados, como datas ou locais | `CNH - Ana Silva - 2023-05-10.md` |
| Manter nome de origem se seguro | `IMG_0001.md` |

Quando as regras especializadas não identificam o documento, a nomenclatura usa títulos, expressões repetidas e campos da abertura, sem executar OCR novamente. Por exemplo, uma oficina pode receber os nomes `Oficina.md`, `Oficina de vitrais - Ana Cruz.md` e `Oficina de vitrais - Ana Cruz - 2026-03-10.md`. Se faltarem detalhes confiáveis, dois níveis podem sugerir o mesmo nome.

O programa compara possíveis títulos no início da leitura. Considera a posição, o destaque, a continuação na linha seguinte e as palavras que voltam a aparecer no texto. Assim, um termo que menciona a carteira de identidade de uma pessoa pode receber os nomes `Termo.md`, `Termo de responsabilidade.md` e `Termo de responsabilidade - 2025-04-07.md`. A data depende de indicação de emissão, assinatura ou fecho reconhecível. Confira a prévia, principalmente se a leitura estiver incompleta ou houver anexos.

Em títulos longos, a sugestão abrevia expressões formais para dar espaço ao assunto. Por exemplo, os três níveis podem sugerir `Contrato.md`, `Contrato de promessa de compra e venda.md` e `Promessa de compra e venda - Vila Azul - Apto 007.md`. No detalhado, o nome do prédio precisa coincidir no subtítulo e na descrição do objeto, junto da unidade. Confira se deseja expor essa informação na pasta. Outros assuntos podem usar um campo como serviço ou projeto quando o texto também o confirma. A data do fecho pode anteceder folhas de assinaturas e não comprova assinatura.

Um comprovante pode receber os nomes `Comprovante bancário.md`, `Comprovante Bradesco.md` e `Comprovante Bradesco - TED - 2025-04-07.md`. O programa procura a instituição de origem ou o canal de emissão. Uma menção ao banco de destino não basta. O nível detalhado pode incluir um favorecido identificado. Em capturas, os controles da interface ajudam a diferenciar publicações, avisos e comentários. A quantidade de blocos vale apenas para a parte reconhecida.

Os três níveis diferem em quantidade de informação. Mesmo o discreto pode incluir dados pessoais presentes no título. A opção de GPS é independente. O nome fica visível a quem vê a pasta. Confira a prévia mesmo ao manter o nome de origem. Dados sensíveis podem permanecer no texto e no índice.

O programa usa regras locais. Quando há dúvida, omite detalhes e conserva nomes genéricos reconhecidos, como os de câmera. Quando o assunto é incerto, o formato pode ajudar a identificar uma planilha, apresentação, captura de tela ou PDF. Sem sinais suficientes, ainda pode aparecer `Documento - 001.md`. O título tem até 50 caracteres, ou 120 para matrículas, certidões de escritura e IPTU no modo Detalhado, sem contar a extensão e o prefixo do lote. Repetições recebem um sufixo dentro desse limite. Os originais ficam intactos.

### Sugestões pelo conteúdo

Após as regras específicas, o programa procura um título curto, uma lista marcada ou uma tabela com colunas regulares na leitura principal. Usa um vocabulário local limitado para evitar levar texto livre ao nome. Por exemplo, uma lista pode gerar `Lista.md`, `Lista de compras.md` ou `Lista de compras - 4 itens.md`. Confira a contagem de linhas, pois quebras do OCR podem alterá-la.

Em telas da Mega-Sena com cabeçalho e linhas reconhecidos, os níveis sugerem `Apostas.md`, `Apostas Mega-Sena.md` e, por exemplo, `Mega-Sena - Concurso 1234 - 2 apostas.md`. O programa conta as apostas visíveis que conseguiu ler. Não inclui dezenas nem dados da conta no título. Um evento citado no menu não identifica a aposta. Se os concursos divergirem ou houver sinal de uma linha incompleta, a sugestão pode ficar sem número e sem contagem.

O processamento reutiliza a leitura já feita, sem consulta externa ou modelo adicional. Em lotes, o consolidado e a pasta usam o mesmo assunto quando disponível. Para uma única entrada reconhecida pela nova regra, a prévia dá ao relatório o prefixo `00 - `. Se preferir, escolha manter o identificador de origem seguro.

### Identificação do imóvel

O modo **Discreto** usa só o tipo. O **Descritivo** procura o número da matrícula ou a inscrição do imóvel no IPTU. O **Detalhado** pode acrescentar o endereço do imóvel e, no IPTU, o exercício. Exemplo fictício — `IPTU 001.234-5 - 2026 - Rua Modelo, 12.md`. A barra em inscrições vira hífen no nome do arquivo. A inscrição pode identificar um imóvel mesmo sem o endereço.

O programa usa os rótulos do documento. O número da guia e o endereço de correspondência não são substitutos da inscrição e da localização do imóvel. Se faltar inscrição, pode restar só o exercício. Confira a prévia. A sugestão de nome não valida o cadastro na prefeitura.

Nos lotes mistos, a pasta e o consolidado podem listar até quatro tipos reconhecidos. Os documentos podem se referir a imóveis diferentes. Confira o original quando a prévia indicar que o número veio de uma leitura alternativa do cabeçalho.

No IPTU, o programa também procura “Inscrição” logo abaixo de “Dados do Imóvel” e reconhece o rótulo “Endereço do Imóvel” quando ele ocupa duas linhas. Confira a sugestão, inclusive os zeros iniciais.

Nas guias em colunas, confira se a inscrição coincide com o índice cadastral do imóvel. O SamuelOCR separa inscrição, lançamento e guia. Quando duas guias da seleção compartilham a inscrição e têm números de guia distintos, a prévia pode acrescentar esses números nos modos Descritivo e Detalhado. O modo Discreto continua usando apenas o tipo.

No Detalhado, a sugestão pode incluir exercício, rua e unidade. Um endereço com rótulo genérico exige confirmação do índice e compatibilidade entre a unidade indicada e o tipo do imóvel. Confira a localização no original, especialmente se houver endereço de correspondência. A pasta e o consolidado usam apenas os detalhes em comum. Sete guias podem representar menos de sete imóveis.

### Leitura de PDFs

Quando o texto embutido é extenso, legível e distribuído pela página, o SamuelOCR pode dispensar a leitura da imagem de fundo. O aviso indica as páginas afetadas. Confira no PDF eventuais carimbos, anotações e alterações que só apareçam na imagem.

No Markdown Inteligente, **Possíveis versões da mesma matrícula** indica as fontes e sugere páginas ou trechos para comparação. Os arquivos continuam separados. A indicação de legibilidade não determina qual versão é mais recente ou juridicamente válida.

### Matrículas imobiliárias

Confira os avisos de **Divergência de área** na leitura da matrícula. O programa compara medidas do mesmo campo na mesma página. Se o quadro do lote e outra leitura da descrição indicarem valores diferentes, verifique a página no original. A ausência de aviso não garante que a medida esteja correta.

Em fichas antigas, a sugestão de endereço pode aproveitar o quadro e a seção de características. O programa só recupera a pontuação defeituosa de um ato quando o cabeçalho e outro ato confirmam o número. A transcrição bruta continua disponível para conferência.

No modo Detalhado, o programa procura o número nos cabeçalhos e nos atos, distingue protocolo e registro anterior e confere lote, quadra e bairro nas fichas em tabela. Uma escritura com ficha anexa pode receber o título **Escritura e Matrícula**. Para acrescentar o número, a referência na escritura precisa concordar com a ficha.

Quando a descrição confirma a rua, o número e o apartamento, o programa pode recuperar o município em uma referência ao mesmo imóvel, mesmo com pequenos erros de reconhecimento no texto. Essa conferência reaproveita a leitura existente. Confira a prévia, especialmente em documentos mistos e com endereços antigos.

A descrição pode ser recomposta a partir de uma leitura alternativa da mesma página quando o endereço é corroborado e os números e medidas coincidem. Blocos muito semelhantes de texto embutido e OCR podem aparecer abreviados. A transcrição bruta individual mantém as leituras realizadas. Confira as divergências no PDF.

A seção **Leitura da matrícula com áreas em m²** padroniza a unidade e conserva as casas decimais. Quando a unidade é duvidosa, como em `12,5000mz`, confira o aviso e a transcrição bruta. As medidas lineares continuam em metros.

| Opção | Exemplo fictício |
| --- | --- |
| Discreto | `Matrícula.md` |
| Descritivo | `Matrícula 02.345.md` |
| Detalhado | `Matrícula 02.345 - Rua das Acácias, 31 - Apto 24 - Centro - Vila Azul MG.md` |

A leitura normalizada recompõe termos imobiliários conhecidos divididos entre linhas e acentua expressões como “neste município” e “da matrícula originária”. A indicação de unidade provável se refere apenas ao m². Os dígitos podem divergir entre leituras. Confira no PDF os valores sinalizados, especialmente quando uma letra parece ocupar o lugar de um algarismo. Confira sempre a grafia na imagem. O número em caixa separada precisa coincidir com o de um registro ou averbação. O modo Detalhado pode usar lote e quadra ou a identificação da casa. Quando a descrição diz “deste município”, a cidade pode ser inferida pelo local dos atos e pela UF no documento. Confira essa inferência na prévia.

O nome detalhado pode revelar a localização do imóvel. Confira a prévia antes de salvar em pasta compartilhada. O programa procura o endereço na descrição do imóvel. Omite o endereço se houver dúvida e conserva apenas o tipo se o número atual for incerto. O cartório pode distinguir títulos repetidos.

### Contas de energia

O nível Discreto indica o tipo. O Descritivo acrescenta a distribuidora e até dois meses de referência. O Detalhado pode incluir o endereço e as unidades. A pasta e o consolidado usam os dados compatíveis do conjunto. Consulte a seção de contas de energia no Markdown Inteligente para conferir o mês e a unidade de cada página. O nome do arquivo pode ficar visível em pastas compartilhadas.

## Organizar arquivos com SamuelOCR

Use a ação separada em **Ações Rápidas** no Finder. No Windows, use **Mostrar mais opções** para um arquivo ou **Enviar para** para um lote. Selecione arquivos locais, como fotos, PDFs e documentos do Office.

1. Escolha **Criar cópias em nova pasta**. Ao lado do primeiro arquivo mantido na prévia, o programa cria uma pasta com assunto, data e hora. Ela reúne as cópias renomeadas e um único Markdown Inteligente com prefixo `00 -`. O índice relaciona cada original à sua cópia. A leitura da prévia serve também para o relatório, sem repetir o OCR. Cada cópia mantém os bytes e a extensão do arquivo, inclusive dados internos como GPS. A data de criação da cópia no sistema pode mudar.
2. Escolha o nível dos títulos. O programa lê o conteúdo localmente. Na prévia, confira os pares de nomes, edite o título sem a extensão ou retire itens da seleção. Os limites são os mesmos dos títulos de Markdown. Retirar um item não o apaga.
3. Na confirmação das cópias, **Criar cópias** já vem selecionado. Clique em **Continuar** para criar a pasta ou escolha **Voltar à prévia** para revisar. Depois da confirmação, só aparece um aviso se a criação falhar. Cancelar a prévia não grava arquivos. O programa numera colisões previstas e informa falhas por item. Se a pasta ficar ocupada ou a gravação falhar, o lote de cópias é cancelado sem substituir arquivos. **Criar Markdown Inteligente** continua disponível separadamente para gerar os Markdown individuais de um lote.
4. **Renomear originais** exige confirmação e pode quebrar links. Para voltar atrás, selecione os arquivos renomeados na mesma pasta, abra a ação e escolha **Desfazer renomeação dos selecionados**. Confira e confirme. Arquivos modificados, movidos, sem registro ou com nome anterior ocupado exigem revisão manual.

O histórico local guarda nomes, caminhos, identificação do arquivo e resumo SHA-256 para a reversão. Fica em `~/Library/Application Support/Samuel OCR/Renomeações` no Mac e em `%LOCALAPPDATA%/Samuel OCR/Renomeações` no Windows. O programa remove o registro ao desfazer. Apagar esses registros manualmente impede a reversão automática.

## Instalação e primeiro uso

1. Em [Releases](https://github.com/samucanews/SamuelOCR/releases), escolha a versão desejada e baixe o ZIP do seu sistema em **Assets**. Os pacotes marcados como **Pre-release** são experimentais.
2. Extraia a pasta inteira e execute o instalador com acesso à internet para baixar as dependências.
3. Selecione um arquivo de teste, clique com o botão direito e escolha uma das ações acima.

| Sistema | Requisitos e instalador | Onde encontrar as ações |
| --- | --- | --- |
| macOS | Apple Silicon, macOS 13 ou posterior e Homebrew. Execute `Instalar.command`. | No Finder, abra **Ações Rápidas**. Se necessário, habilite as ações em **Personalizar**. |
| Windows | Windows 10 ou 11 x64 com WinGet. Execute `Instalar.cmd`. | No Explorador, use o menu de contexto. No Windows 11, abra **Mostrar mais opções**. Para vários arquivos, use **Enviar para → Criar Markdown Inteligente**. |

O instalador do Mac faz backup das ações Markdown que substitui. O pacote para macOS ainda não é notarizado. No Windows, o pacote e a extensão opcional do menu moderno ainda não têm assinatura digital.

<details>
<summary>Menu moderno do Windows 11 (opcional)</summary>

O menu clássico funciona sem a extensão. Para testar o menu moderno em ambiente controlado, execute `AtivarMenu11.cmd` como administrador na mesma conta, se o arquivo estiver no pacote. A instalação pode afetar outras contas. Se o Windows bloquear a extensão, mantenha o menu clássico e preserve as políticas de segurança do sistema.

</details>

## Como conferir um lote

Ao escolher uma nomenclatura para várias fontes, confira também o consolidado na prévia. Ele começa por `00 -` e pode indicar o tipo, o assunto comum, a quantidade de arquivos ou uma diferença entre versões. Por exemplo, duas autorizações de uso podem resultar em `00 - Autorizações de uso - Com e sem garantia.md`. Quando há de dois a quatro tipos reconhecidos, o nome pode listá-los pela ordem de seleção. Se algum tipo for incerto ou a lista ficar longa, a prévia usa “Documentos diversos”. A pasta segue o formato `Markdown Inteligente - Assunto - AAAA-MM-DD HHhMM`. O horário local da prévia é preservado ao confirmar.

A prévia mostra a pasta junto com os arquivos. Para uma fonte com título reconhecido, a pasta também usa o assunto do relatório. O prefixo 00, a extensão e as repetições de “Markdown Inteligente” ficam fora do assunto. Sem título confiável, ao manter o nome de origem ou se faltar espaço no caminho, a pasta mantém apenas o prefixo e a data e hora. Em caso de conflito, recebe `(2)`, `(3)` e assim por diante. Confira o assunto antes de salvar em locais compartilhados.

O programa tenta reunir títulos quebrados entre linhas e separar indicações de logotipo e campos de formulário. Confira palavras como “com”, “sem” e “não” no modo Detalhado. A sugestão não altera a transcrição.

Por exemplo, selecione duas matrículas e uma guia de IPTU. Escolha **Criar Markdown Inteligente** e o nível **Descritivo**. A pasta criada ao lado do primeiro arquivo pode ficar assim, com identificadores fictícios.

```text
Markdown Inteligente - Matrículas e IPTU - 3 arquivos - 2027-01-02 10h30/
├── 00 - Matrículas e IPTU - 3 arquivos.md
├── 01 - Matrícula 12.345.md
├── 02 - Matrícula 67.890.md
└── 03 - IPTU 001.234-5.md
```

1. **Comece pelo arquivo 00.** Confira quantos arquivos foram processados e veja se há falhas, divergências ou outras pendências.
2. **Compare as fontes.** Confira os números de porta, os livros e as unidades. Um registro anterior pode ter o mesmo número de uma matrícula de outro imóvel. Em certidões de casamento, confira a data do casamento e a emissão de cada via.
3. **Revise os campos em dúvida.** Use o arquivo e a página indicados, quando disponíveis, para localizar o trecho no original. Os Markdown individuais trazem detalhes das leituras de OCR que o consolidado resume.

Com um único arquivo, a ação gera apenas o relatório com a análise e a transcrição. Também é possível selecionar arquivos Markdown existentes para reaproveitar leituras anteriores.

Em **Linhas de OCR com baixa confiança**, procure o arquivo, a página e o motor. Por exemplo, `Vision — L3–L5` indica as linhas 3 a 5 daquela leitura. Confira os trechos na auditoria do arquivo. Esses avisos podem aparecer mesmo com zero divergências e zero pendências.

## O que o SamuelOCR reconhece

- **Listas manuscritas e somas** — quando nomes e valores aparecem na mesma linha, procure a tabela em **Conferência de somatórios**. O programa informa se a soma é compatível, divergente ou inconclusiva. Um número isolado ao final da lista é apenas um possível total. Confira nomes, números e rasuras mesmo quando a soma fecha. O cálculo usa a [notação brasileira](docs/Calculos/Guia-Somatorios.md) e mantém o texto original.
- **Margens e placas em fotos de veículos** — se o começo do título da autorização de transferência estiver cortado, o programa procura uma leitura completa do cabeçalho na mesma foto. Confira nome, RG e endereço no original. Mesmo com formato válido, uma placa pouco legível pode gerar até duas releituras do campo. Se houver grafias diferentes ou releitura inconclusiva, confira o aviso em **Conferência de placas**.
- **Telefones e Pix** — nas novas conversões, procure **Dados de contato** e **Dados de pagamento**. O SamuelOCR compara a chave numérica com telefones e CPFs da mesma página. Se a chave repetir o celular, indica a coincidência. Uma chave de 11 dígitos isolada fica com tipo indeterminado. O DDD indica uma área de numeração. A comparação local não confirma localização, cadastro da chave ou titularidade.
- **Fotos, digitalizações e PDFs** — aproveita o texto selecionável e usa OCR para ler imagens. Quando o modelo é incerto, mantém a leitura geral.
- **Mais de um documento na foto** — dois protocolos de depósito com cabeçalhos, controles, horários e valores reconhecidos podem aparecer em blocos separados por lado. Em comprovantes de emolumentos inclinados e listas com texto impresso de lado, confira a folha principal provável, as margens e os trechos de origem incerta. A separação organiza o texto no individual e no Markdown Inteligente. A leitura original fica no individual. Quando faltam pistas, a foto segue com a leitura geral.
- **Cálculos manuscritos em fotos** — se a leitura principal estiver fragmentada e com baixa confiança, o programa pode preferir outra leitura já disponível com várias linhas de valores e anotações. Confira nomes, dígitos e separadores na foto. As alternativas ficam no Markdown individual. A seleção não confere somas.
- **Orientação das fotos** — após aplicar o EXIF, o programa pode girar a cópia de leitura em 90°, 180° ou 270° e registrar a decisão na auditoria. Fotos com pouco texto ou várias direções podem exigir conferência manual. O ajuste pelo conteúdo se aplica à foto inteira, antes das releituras de campos. PDFs e recortes de documentos separados seguem o fluxo anterior.
- **Listas por posição** — quando há datas alinhadas e duas colunas de texto, o programa pode separar os dois lados de um livro aberto. Confira as linhas de cada lado na foto. Um traço marca uma lacuna ou posição incerta. Trechos sem associação segura e leituras originais ficam disponíveis para revisão. Uma linha pode ser preenchida por outro motor quando a data e o outro campo coincidem. A grafia cursiva ainda pode conter erros.
- **Documentos veiculares** — indica por página o modelo provável de CRV, CRLV, CRLV-e, ATPV-e ou recibo de transferência. A classificação usa o título e os campos próximos. Quando encontra o campo RENAVAM, compara as leituras e confere o [dígito verificador](docs/Calculos/Guia-RENAVAM.md). Também confere a estrutura do [chassi e VIN](docs/Calculos/Guia-VIN.md) e compara o ano-modelo quando disponível. Distingue [placas antigas e Mercosul](docs/Calculos/Guia-Placas.md) e separa a placa anterior e sua UF. Separa [número do CRV, códigos de segurança e motor](docs/Calculos/Guia-Identificadores-Veiculares.md). Quando há dúvida, pode reler a região da imagem com contraste ajustado. Sem título, pode identificar um fragmento veicular e conferir os campos visíveis. A marca [PROVÁVEL] indica uma leitura com mais apoio nos recortes. Consulte as alternativas no Markdown individual. A auditoria individual pode conter códigos de segurança completos. Confira os candidatos no original.
- **Pessoas e veículos** — relaciona os nomes e papéis indicados no formulário aos veículos de cada página. O Markdown Inteligente reúne vínculos por CPF ou CNPJ e destaca sobrenomes em comum para revisão. Quando faltam dados seguros para associar o nome ao CPF ou CNPJ, procure **Vínculo documental parcial**. Confira as grafias alternativas e o CPF preferencial no original antes de usar. A coincidência de sobrenome não identifica uma pessoa nem comprova parentesco.
- **Documentos brasileiros** — procura campos como nomes, datas e identificadores em CNHs, RGs, CINs, certidões e matrículas de imóveis. Em fichas de locação reconhecidas, organiza os dados na ordem de preenchimento.
- **Capturas de tela** — associa horários e domínios às linhas de tabelas e procura trechos sobrepostos entre capturas.
- **Arquivos ZIP** — processa itens compatíveis e avisa sobre arquivos protegidos ou sem leitura. Não abre ZIPs aninhados. Os limites são 200 itens, 128 MiB por item e 512 MiB descompactados por pacote.

## Metadados e privacidade

Na seção **Metadados do arquivo**, confira formato, tamanho em bytes e, quando disponíveis, resolução, data e hora originais da captura, fuso, fabricante, modelo, lente, orientação e ajustes da câmera. Em PDF, DOCX, XLSX e PPTX, as datas internas indicam criação e modificação. Cada informação pode estar ausente ou incorreta. A data de captura de uma foto de uma carta é diferente da data escrita nela.

O Markdown Inteligente apresenta a **Cronologia das fotografias** quando há pelo menos duas imagens distintas e uma captura válida. Consulte o número do arquivo no índice. O relatório separa as horas sem fuso e identifica as fotos sem data. Repetições de modelo não identificam um aparelho específico.

### Privacidade das fotos

Quando você seleciona imagens no Finder ou no Explorador, o SamuelOCR pergunta uma vez por lote quais metadados incluir. A janela aparece antes de converter, copiar ou criar o Markdown Inteligente. A escolha vale para todas as imagens selecionadas nessa execução, inclusive nos Markdown individuais do lote.

| Escolha | Dados incluídos quando disponíveis |
| --- | --- |
| **Sem GPS** (pré-selecionado) | Formato, tamanho, resolução, data, hora, fuso, câmera, lente, orientação, ajustes, autoria e software |
| **Incluir GPS** | Todos os anteriores mais localização GPS exata |

**Cancelar** interrompe o lote inteiro antes da leitura, sem gerar saídas nem substituir a área de transferência. A próxima execução começa no padrão. A escolha não modifica as fotos nem oculta informações no texto ou no nome do arquivo.

A janela usa as extensões JPG, JPEG, PNG, HEIC, HEIF, TIFF, TIF, BMP e WEBP, inclusive para capturas de tela. Em lotes mistos, a autorização não se estende a PDFs, documentos, relatórios existentes ou imagens dentro de ZIP. Sem imagens selecionadas diretamente, não há pergunta. O menu clássico do Windows opera por arquivo. Para reunir uma seleção, use o menu moderno ou Enviar para → Criar Markdown Inteligente.

### Opções pelo Terminal

Ao chamar o conversor diretamente pelo Terminal, a variável `SAMUELOCR_METADADOS` permite escolher campos específicos. A opção vale para **todo o lote**. Não a grave no perfil do sistema.

| Opção | Informação que pode aparecer |
| --- | --- |
| `gps` | Latitude e longitude EXIF em graus decimais, somente com par e hemisférios válidos |
| `autoria` | Autor e, em arquivos Office, último editor |
| `titulo` | Título interno do PDF ou Office |
| `software` | Programa gerador ou software EXIF |
| `sistema` | Modificação e, se disponível, criação no sistema em UTC, exceto itens extraídos de ZIP |

Exemplo no Terminal após instalar no Mac. Substitua o caminho pela foto desejada. Este comando inclui a localização exata no Markdown Inteligente.

```zsh
base="$HOME/Library/Application Support/Samuel OCR/v4.0-alpha.1"
SAMUELOCR_METADADOS=gps "$base/runtime/bin/python" "$base/inteligente.py" "$HOME/Downloads/foto.jpg"
```

Para combinar opções, separe por vírgulas sem espaços, como `titulo,software`. Na linha de comando, sem a variável, a exportação volta ao padrão. Para recuperar campos omitidos, processe o original. As ações gráficas usam a escolha da janela.

O SamuelOCR não consulta mapas nem envia coordenadas. Não exporta altitude nem números de série do EXIF. Os controles se aplicam à seção gerada pelo aplicativo. Dados presentes nos nomes, no texto, em imagens ou em relatórios já compartilhados podem continuar visíveis. O original mantém seus metadados. Revise o resultado antes de compartilhar.

## Revisão e privacidade

O OCR pode confundir caracteres ou omitir trechos. Confira nomes, números, datas e valores importantes no original. A confiança da leitura, o cálculo dos dígitos verificadores e o vencimento de um documento são avaliações separadas. **Dígitos compatíveis não comprovam autenticidade, titularidade ou situação cadastral.**

O SamuelOCR não envia automaticamente a transcrição para uma IA nem consulta a Receita Federal. O Markdown e a área de transferência podem conter dados pessoais. Revise o conteúdo antes de compartilhá-lo e use exemplos fictícios ao relatar problemas no GitHub.

## Documentação

- [Histórico de alterações](CHANGELOG.md) e [planejamento](docs/Melhorias-Futuras.md)
- [Como interpretar o Markdown Inteligente](docs/Padrao-Markdown-Inteligente.md)
- [Cálculos, fontes e limites das verificações](docs/Calculos/README.md)
- [Arquitetura](ARQUITETURA.md) e [guia de desenvolvimento](DESENVOLVIMENTO.md)

## Licença e créditos

Desenvolvido por **Samuel Vinicius Lustosa Chaves** com base no [Microsoft MarkItDown](https://github.com/microsoft/markitdown).

Copyright © 2026 Samuel Vinicius Lustosa Chaves. O código original do SamuelOCR é distribuído sob a [licença MIT](LICENSE), a mesma licença do MarkItDown.

Consulte os [créditos e avisos de terceiros](THIRD_PARTY_NOTICES.txt) para conhecer as licenças das tecnologias utilizadas. Este projeto é independente e não é afiliado às empresas citadas.
