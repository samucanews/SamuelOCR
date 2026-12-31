# Desenvolvimento no Mac mini e no MacBook Air M1

Use uma cópia Git independente em `~/Projetos/SamuelOCR` em cada Mac.
Execute os comandos de desenvolvimento dentro do repositório.

## Mac mini — mudança local uma única vez

Feche editores que estejam usando a pasta. Confira o caminho e execute
o bloco abaixo para mover a pasta inteira, inclusive .git e arquivos locais.
Se o destino existir, pare e confira as duas cópias.

```bash
(
  set -eu
  origem="$HOME/Documents/Codex/2026-12-28/new-chat/SamuelOCR-Repo"
  destino="$HOME/Projetos/SamuelOCR"
  test -d "$origem/.git"
  test ! -e "$destino" && test ! -L "$destino" || exit 1
  mkdir -p "$HOME/Projetos"
  mv -n "$origem" "$destino"
  git -C "$destino" status -sb
)
```

Reabra o projeto pelo novo caminho no Codex. Confira caminhos absolutos
em atalhos e recrie ambientes virtuais que dependam do caminho antigo.

## M1 — primeira cópia

Depois de enviar os commits desejados ao GitHub, com GitHub CLI autenticado:

```bash
mkdir -p ~/Projetos &&
gh repo clone samucanews/SamuelOCR ~/Projetos/SamuelOCR
```

Para transferir sem publicar, faça um commit local dos arquivos revisados.
No Mac mini, na raiz do projeto, use um nome de arquivo ainda livre:

```bash
test ! -e ~/SamuelOCR.bundle &&
git bundle create ~/SamuelOCR.bundle main &&
git bundle verify ~/SamuelOCR.bundle
```

Envie o bundle por AirDrop ao M1. Com o arquivo em Downloads e o destino livre:

```bash
mkdir -p ~/Projetos &&
git clone -b main ~/Downloads/SamuelOCR.bundle ~/Projetos/SamuelOCR &&
git -C ~/Projetos/SamuelOCR remote set-url origin https://github.com/samucanews/SamuelOCR.git
```

O bundle leva o histórico de main até o último commit local. Arquivos sem
commit, dependências e instalações do Finder ficam na máquina de origem.

## Antes de viajar

Confira os requisitos do [README](README.md). Com internet disponível,
gere e instale o pacote no M1. Na raiz do projeto:

```bash
python3 build.py macos &&
versao=$(python3 -c 'from core.versao import VERSION; print(VERSION)') &&
zsh "dist/SamuelOCR-$versao-macos/Instalar.command"
```

Teste as ações do Finder com uma imagem e um PDF fictícios, inclusive offline.
Com as dependências instaladas, rode os testes com o Python do projeto:

```bash
py="$HOME/Library/Application Support/Samuel OCR/v4.0-alpha.1/runtime/bin/python"
"$py" -m unittest discover -s tests -p 'test_*.py' &&
"$py" verify.py
```

## Alternar máquinas

- Ao começar, confira `git status -sb` e `git log -1 --oneline`. Na main limpa
  e com internet, execute `git pull --ff-only origin main`.
- Ao terminar, revise `git diff`, adicione apenas arquivos escolhidos e confira
  `git diff --cached`. Faça o commit. Quando quiser sincronizar, use
  `git push origin main`. Confirme que o envio terminou antes de trocar de Mac.
- Sem rede, faça commits locais e sincronize quando voltar. Se houver
  divergência, examine `git log --oneline --left-right HEAD...origin/main`
  após `git fetch origin`. Evite forçar o envio.
- Para uma pré-release, confira os dois jobs do mesmo commit, os ZIPs,
  as versões e os instaladores antes de publicar.

## Compilação e distribuição

O código compartilhado está em `core/`. O Mac usa Apple Vision e Tesseract. O Windows usa Tesseract e, quando disponível, RapidOCR.

- No Mac, execute `python3 build.py macos`. Para recompilar o auxiliar, use `swiftc -target arm64-apple-macosx13.0 macos/Recursos/vision.swift -o macos/Recursos/vision`.
- No Windows x64, execute `explorer\build.cmd` com MSVC e Windows SDK, depois `py -3.12 build.py windows`.
- Os pacotes ficam em `dist/`. O GitHub Actions testa os dois sistemas. A posição dos comandos no menu moderno precisa de validação no Windows 11.

## Como registrar mudanças

- Durante o desenvolvimento, reúna as novidades no topo do [histórico](CHANGELOG.md), em uma seção **Ainda não publicado**. Descreva o efeito para quem usa o aplicativo e agrupe ajustes relacionados.
- Ao publicar, substitua esse título pela versão com link para a release e a data de publicação. Inclua as etapas intermediárias na mesma entrada.
- Revise o [README](README.md) quando mudarem os requisitos, a instalação, o uso, os resultados ou os limites do aplicativo. O link para Releases dispensa trocar o número da versão a cada publicação.
