# SamuelOCR

Transforme fotos, PDFs e outros documentos em **arquivos Markdown** pelo Finder ou pelo Explorador do Windows. O reconhecimento de texto (OCR) funciona no computador, inclusive sem internet após a instalação.

[Baixar para macOS ou Windows](https://github.com/samucanews/SamuelOCR/releases) · [Histórico de alterações](CHANGELOG.md) · [Documentação técnica](ARQUITETURA.md)

## Escolha o que fazer com os arquivos

| Se você quer… | Escolha | O que acontece |
| --- | --- | --- |
| Guardar uma transcrição | **Converter para Markdown** | Salva um arquivo `.md` ao lado do original. Se o nome já existir, numera a nova cópia. |
| Colar o texto em outro aplicativo | **Copiar como Markdown** | Substitui o conteúdo da área de transferência pelo texto convertido. |
| Conferir dados de um ou mais documentos | **Criar Markdown Inteligente** | Organiza os dados por fonte e destaca campos que precisam de revisão. Em lote, também gera os arquivos individuais. |

Os originais são preservados. Você pode ler o Markdown em um editor de texto ou usá-lo com um assistente de IA de sua escolha. A conversão dispensa conta em serviços de IA.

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

Imagine que você tenha uma CNH e duas vias de uma certidão de casamento. Selecione os três arquivos e escolha **Criar Markdown Inteligente**. Abra a pasta com data e hora criada ao lado do primeiro arquivo selecionado.

```text
Markdown Inteligente - …/
├── 00 - Markdown Inteligente.md
├── 01 - CNH.md
├── 02 - Certidão antiga.md
└── 03 - Certidão recente.md
```

1. **Comece pelo arquivo 00.** Confira quantos arquivos foram processados e veja se há falhas, divergências ou outras pendências.
2. **Compare as fontes.** Se houver dados suficientes, o relatório relaciona as vias do mesmo registro, distingue a data do casamento da emissão de cada via e destaca diferenças de grafia.
3. **Revise os campos em dúvida.** Use o arquivo e a página indicados, quando disponíveis, para localizar o trecho no original. Os Markdown individuais trazem detalhes das leituras de OCR que o consolidado resume.

Com um único arquivo, a ação gera apenas o relatório com a análise e a transcrição. Também é possível selecionar arquivos Markdown existentes para reaproveitar leituras anteriores.

## O que o SamuelOCR reconhece

- **Fotos, digitalizações e PDFs** — aproveita o texto selecionável e usa OCR para ler imagens. Quando o modelo é incerto, mantém a leitura geral.
- **Documentos veiculares** — indica por página o modelo provável de CRV, CRLV, CRLV-e, ATPV-e ou recibo de transferência. A classificação usa o título e os campos próximos. Quando encontra o campo RENAVAM, compara as leituras e confere o [dígito verificador](docs/Calculos/Guia-RENAVAM.md). Também confere a estrutura do [chassi e VIN](docs/Calculos/Guia-VIN.md) e compara o ano-modelo quando disponível. Distingue [placas antigas e Mercosul](docs/Calculos/Guia-Placas.md) e separa a placa anterior e sua UF. Separa [número do CRV, códigos de segurança e motor](docs/Calculos/Guia-Identificadores-Veiculares.md). Quando há dúvida, pode reler a região da imagem com contraste ajustado. Sem título, pode identificar um fragmento veicular e conferir os campos visíveis. A marca [PROVÁVEL] indica uma leitura com mais apoio nos recortes. Consulte as alternativas no Markdown individual. A auditoria individual pode conter códigos de segurança completos. Confira os candidatos no original.
- **Pessoas e veículos** — relaciona os nomes e papéis indicados no formulário aos veículos de cada página. O Markdown Inteligente reúne vínculos por CPF ou CNPJ e destaca sobrenomes em comum para revisão. Quando faltam dados seguros para associar o nome ao CPF ou CNPJ, procure **Vínculo documental parcial**. Confira as grafias alternativas e o CPF preferencial no original antes de usar. A coincidência de sobrenome não identifica uma pessoa nem comprova parentesco.
- **Documentos brasileiros** — procura campos como nomes, datas e identificadores em CNHs, RGs, CINs, certidões e matrículas de imóveis. Em fichas de locação reconhecidas, organiza os dados na ordem de preenchimento.
- **Capturas de tela** — associa horários e domínios às linhas de tabelas e procura trechos sobrepostos entre capturas.
- **Arquivos ZIP** — processa itens compatíveis e avisa sobre arquivos protegidos ou sem leitura. Não abre ZIPs aninhados. Os limites são 200 itens, 128 MiB por item e 512 MiB descompactados por pacote.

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
