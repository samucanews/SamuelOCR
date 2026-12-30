# SamuelOCR

O **SamuelOCR** é um gerador de Markdown para macOS e Windows. Converte imagens, PDFs e outros documentos em texto organizado para leitura por pessoas e assistentes de IA.

Seu diferencial é o **Criar Markdown Inteligente**. Selecione vários arquivos para cruzar informações, localizar dados em comum e conferir possíveis divergências com a indicação do arquivo e da página, quando disponível. A análise funciona localmente e não exige uma conta em um serviço de IA.

Desenvolvido por **Samuel Vinicius Lustosa Chaves** com base no [Microsoft MarkItDown](https://github.com/microsoft/markitdown). O projeto combina conversão de documentos, reconhecimento óptico de caracteres (OCR) e organização de campos em português do Brasil.

## Como usar

| Ação | Resultado |
|---|---|
| Converter para Markdown | Salva o texto ao lado do original. |
| Copiar como Markdown | Copia o conteúdo para a área de transferência. |
| Criar Markdown Inteligente | Cria uma pasta com os arquivos individuais e uma análise conjunta. |

### Criar Markdown Inteligente · 4.1 Alpha 2

1. Selecione os arquivos no Finder ou no Explorador.
2. No Mac, clique com o botão direito e abra **Ações Rápidas**. No Windows 11 com a extensão instalada, use o menu moderno. No Windows clássico, para vários arquivos use **Enviar para → Criar Markdown Inteligente**.
3. Abra a pasta **Markdown Inteligente** com data e hora ao lado do primeiro arquivo selecionado. Comece por **00 - Markdown Inteligente.md**.

Com cinco arquivos processados, você recebe cinco Markdown individuais e um consolidado com o conteúdo completo. Com um arquivo, recebe apenas o Markdown analisado. O aplicativo processa um documento por vez, reutiliza arquivos Markdown existentes e registra falhas sem interromper o restante do lote.

O cruzamento procura CPF, CNPJ, matrícula civil e Código Nacional de Matrícula de imóveis (CNM) com dígitos compatíveis. Campos rotulados iguais, como nome, endereço e filiação, sugerem possíveis vínculos. Quando páginas com o mesmo CPF ou CNPJ apresentam valores diferentes, o relatório destaca os campos para revisão. Um identificador comum na página não garante que todos os dados pertençam à mesma pessoa. Confira as fontes antes de usar o resultado.

### O que mudou na Alpha 2

- O consolidado reúne campos complementares por pessoa, empresa, referência de registro civil ou endereço e unidade. Cada valor remete à fonte. Divergências de grafia são mantidas para revisão.
- Para certidões, compare livro, folha, termo, cartório e data. A mesma numeração pode existir em cartórios diferentes. No RG antigo, o resumo tenta identificar número, datas e referência de casamento.
- Em guias compatíveis, o programa compara base de cálculo, alíquota impressa e imposto. Um pagamento de valor coincidente é uma hipótese para conferência. Se houver mais de uma unidade com o mesmo valor, o pagamento fica sem associação.
- Arquivos ZIP passam por leitura sequencial. PDFs e imagens internos usam OCR. O relatório lista itens sem texto, protegidos por senha ou de formato sem suporte. Não há abertura de ZIPs aninhados. Limites por ZIP — 200 itens, 128 MiB por item e 512 MiB descompactados.
- Para recuperar um ZIP que na versão anterior gerou apenas nomes de arquivos, selecione novamente o ZIP original. Um Markdown sem o conteúdo dos anexos não permite recuperá-los.

A identificação dos campos depende da legibilidade e dos rótulos. Arquivos de origem não são alterados. O aplicativo evita incluir o caminho local do ZIP no relatório. Revise o conteúdo antes de compartilhar, inclusive dados pessoais, nomes de arquivos e caminhos que façam parte dos próprios documentos.

Em um PDF com texto selecionável, o programa tenta manter os rótulos próximos dos valores. Em uma foto ou digitalização, o OCR lê a imagem. O Markdown preserva a transcrição e, quando possível, inclui leituras alternativas, resumos e avisos de conferência.

## Documentos brasileiros

- **CNH, RG e CIN** — auxilia na leitura de nomes, datas e identificadores. A verificação matemática do CPF não confirma titularidade, autenticidade ou situação cadastral.
- **Fichas cadastrais de locação** — em modelos reconhecidos, organiza as orientações para que a IA apresente os dados na sequência de preenchimento do seguro-fiança.
- **Certidões, matrículas, faturas e outros documentos** — mantém a leitura geral mesmo quando não reconhece um modelo específico.

Revise nomes, números, datas e valores no original. O OCR pode omitir informações ou confundir caracteres, especialmente em fotos desfocadas e documentos manuscritos.

## Instalação

Baixe o ZIP do seu sistema em [Releases](https://github.com/samucanews/SamuelOCR/releases) e extraia a pasta inteira. A instalação requer internet para obter as dependências.

### macOS

Requer Apple Silicon, macOS 13 ou posterior e Homebrew. Execute `Instalar.command`. Se necessário, habilite as três ações no Finder em **Ações Rápidas → Personalizar**. O instalador faz backup das ações Markdown que substitui. O pacote ainda não é notarizado.

### Windows 10 e 11 x64

Execute `Instalar.cmd` com o WinGet disponível. No Windows 11, as três ações ficam em **Mostrar mais opções**.

> **Menu moderno do Windows 11 • instalação opcional**
>
> A extensão está em fase alfa e ainda não tem assinatura digital. O menu clássico funciona sem ela. Para testar em ambiente controlado, execute `AtivarMenu11.cmd` como administrador na mesma conta, se disponível no pacote. A instalação pode afetar outras contas. Se houver bloqueio, mantenha o menu clássico e preserve as políticas de segurança do Windows.

## Privacidade

O OCR de arquivos locais é executado no computador. O SamuelOCR não envia automaticamente a transcrição para um assistente de IA nem consulta a Receita Federal. O Markdown e a área de transferência podem conter dados pessoais. Antes de usar um serviço externo, revise o conteúdo e remova o que não for necessário. Use dados fictícios ao relatar problemas no GitHub.

## Desenvolvimento

O código compartilhado está em `core/`. O Mac usa Apple Vision e Tesseract. O Windows usa Tesseract e, quando disponível, RapidOCR.

- No Mac, execute `python3 build.py macos`. Para recompilar o auxiliar, use `swiftc -target arm64-apple-macosx13.0 macos/Recursos/vision.swift -o macos/Recursos/vision`.
- No Windows x64, execute `explorer\build.cmd` com MSVC e Windows SDK, depois `py -3.12 build.py windows`.
- Os pacotes ficam em `dist/`. O GitHub Actions testa os dois sistemas. A posição dos comandos no menu moderno precisa de validação no Windows 11.

## Licença e créditos

Copyright © 2026 Samuel Vinicius Lustosa Chaves. O código original do SamuelOCR é distribuído sob a [licença MIT](LICENSE), a mesma licença do MarkItDown.

Consulte os [créditos e avisos de terceiros](THIRD_PARTY_NOTICES.txt) para conhecer as licenças das tecnologias utilizadas. Este projeto é independente e não é afiliado às empresas citadas.
