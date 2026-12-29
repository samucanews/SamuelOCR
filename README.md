# SamuelOCR

O SamuelOCR transforma fotos, imagens e documentos brasileiros em Markdown para facilitar a leitura por pessoas e assistentes de inteligência artificial. Com um clique no Finder ou no Explorador de Arquivos, você pode salvar a transcrição ao lado do original ou copiá-la para colar em uma conversa com a IA.

Desenvolvido por **Samuel Vinicius Lustosa Chaves** com base no [Microsoft MarkItDown](https://github.com/microsoft/markitdown). O projeto combina conversão de documentos, reconhecimento óptico de caracteres (OCR) e organização de campos em português do Brasil.

## Como usar

1. Selecione um arquivo e clique com o botão direito.
2. Escolha **Converter para Markdown** para criar um arquivo `.md` ou **Copiar como Markdown** para enviar o texto à área de transferência.
3. Revise os dados e compartilhe apenas os trechos necessários.

Em um PDF com texto selecionável, o programa tenta manter os rótulos próximos dos valores. Em uma foto ou digitalização, o OCR lê a imagem. O Markdown preserva a transcrição e, quando possível, inclui leituras alternativas, resumos e avisos de conferência.

## Documentos brasileiros

- **CNH, RG e CIN** — auxilia na leitura de nomes, datas e identificadores. A verificação matemática do CPF não confirma titularidade, autenticidade ou situação cadastral.
- **Fichas cadastrais de locação** — em modelos reconhecidos, organiza as orientações para que a IA apresente os dados na sequência de preenchimento do seguro-fiança.
- **Certidões, matrículas, faturas e outros documentos** — mantém a leitura geral mesmo quando não reconhece um modelo específico.

Revise nomes, números, datas e valores no original. O OCR pode omitir informações ou confundir caracteres, especialmente em fotos desfocadas e documentos manuscritos.

## Instalação

Baixe o ZIP do seu sistema em [Releases](https://github.com/samucanews/SamuelOCR/releases) e extraia a pasta inteira. A instalação requer internet para obter as dependências.

### macOS

Requer Apple Silicon, macOS 13 ou posterior e Homebrew. Execute `Instalar.command`. Se necessário, habilite as duas ações no Finder em **Ações Rápidas → Personalizar**. O instalador faz backup das ações Markdown que substitui. O pacote ainda não é notarizado.

### Windows 10 e 11 x64

Execute `Instalar.cmd` com o WinGet disponível. No Windows 11, as duas ações ficam em **Mostrar mais opções**.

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
