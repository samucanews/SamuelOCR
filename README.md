# Samuel OCR

Conversão local para Markdown no Finder e no Explorador. O núcleo Python em core/ é compartilhado. Validação matemática de CPFs, comparação de leituras e resumos auxiliares não substituem os originais.

## Versões

- v3.6.0 preserva a versão anterior do Mac em macos/.
- v4.0.0-alpha.1 inicia o núcleo comum. No Mac, Apple Vision e Tesseract. No Windows, Tesseract e RapidOCR opcional. Ainda requer validação no Windows real.

## Montagem e instalação

Execute `python3 build.py` na raiz ou `py -3.12 build.py` no Windows. Os ZIPs completos ficam em dist/. Extraia o pacote da sua plataforma antes de instalar. As pastas de fonte isoladas não contêm o núcleo completo.

- Mac Apple Silicon com Homebrew. Execute Instalar.command no pacote montado. A instalação substitui os dois fluxos após backup. Para voltar, restaure os fluxos anteriores em ~/Library/Services. Ative as ações no Finder. Use --teste para não instalar os fluxos.
- Windows x64 com WinGet. Execute Instalar.cmd. Veja windows/LEIA-ME.txt para requisitos e remoção. O menu clássico funciona por arquivo. O pacote baixa dependências e requer internet na instalação.
- Para atualizar, baixe o artefato de uma execução bem-sucedida em Actions, extraia o ZIP interno e execute o instalador da plataforma. A opção de executar manualmente também fica em Actions.

## Privacidade

Não adicione documentos de clientes ao projeto. Os testes usam dados sintéticos. Confira sempre os arquivos em preparação antes de enviar alterações. O workflow tem acesso de leitura ao conteúdo e publica apenas pacotes de software como artefatos. O código não consulta a Receita Federal.

## Desenvolvimento

Após alterar core/, execute os testes de Recursos no pacote montado, depois verifique os menus em uma sessão gráfica. No macOS o auxiliar arm64 já está no projeto. Para recompilar, use swiftc -target arm64-apple-macosx13.0 macos/Recursos/vision.swift -o macos/Recursos/vision. Os pacotes não são notarizados ou assinados comercialmente.

### Windows 11 x64 experimental

A alpha 2 mantém a pasta interna alpha1 para atualizar a instalação existente. O GitHub Actions compila explorer/build.cmd com MSVC e Windows SDK antes de montar o ZIP. A compilação local fora do Windows não inclui a extensão. Para teste, siga windows/LEIA-ME.txt. Mantenha o MSIX sem assinatura restrito a testes. Para distribuição, remova o OID especial, ajuste o Publisher e assine o pacote.
