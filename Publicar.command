#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
repo=samucanews/SamuelOCR
if ! gh api user --jq .login >/dev/null; then
 echo "Não consegui consultar a conta. Confira a internet. Se a credencial expirou, execute gh auth login --hostname github.com --web e tente novamente."
 exit 1
fi
[[ $(gh api user --jq .login) == samucanews ]] || { echo 'Conta incorreta. Selecione samucanews no GitHub CLI.'; exit 1; }
[[ -z $(git status --porcelain) ]] || { echo 'Há alterações locais. Confira antes de publicar.'; exit 1; }
if ! gh repo view "$repo" --json id >/dev/null 2>&1; then
 gh repo create "$repo" --private --description "Samuel OCR | Conversão local de documentos em Markdown para Mac e Windows"
fi
[[ $(gh repo view "$repo" --json visibility --jq .visibility) == PRIVATE ]] || { echo 'O repositório não é privado. Envio interrompido.'; exit 1; }
url="https://github.com/$repo.git"
if ! git remote get-url origin >/dev/null 2>&1; then git remote add origin "$url"; fi
[[ $(git remote get-url --push origin) == "$url" ]] || { echo 'Destino diferente do esperado.'; exit 1; }
git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push --atomic -u origin main refs/tags/v3.6.0 refs/tags/v4.0.0-alpha.1
echo "Publicado em https://github.com/$repo"
echo "Acompanhe os testes em https://github.com/$repo/actions"
