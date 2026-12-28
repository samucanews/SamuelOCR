#!/bin/zsh
set -eu
cd "${0:A:h}/Recursos"
export PATH="/opt/homebrew/bin:$HOME/.local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
[[ $(uname -m) == arm64 && $(sw_vers -productVersion | cut -d. -f1) -ge 13 ]] || { echo 'Requer Apple Silicon e macOS 13 ou superior em sessão nativa.'; exit 1; }
if ! command -v brew >/dev/null; then
 echo 'Instale o Homebrew pelo site oficial https://brew.sh e abra novamente este instalador.'
 open https://brew.sh
 exit 1
fi
if ! command -v uv >/dev/null || ! command -v tesseract >/dev/null || ! tesseract --list-langs | grep -qx por; then
 brew install uv tesseract tesseract-lang
fi
for lang in por eng; do tesseract --list-langs | grep -qx "$lang"; done
umask 077
base="$HOME/Library/Application Support/Samuel OCR/v4.0-alpha.1"
services="$HOME/Library/Services"
mkdir -p "$base" "$services"
bin="$HOME/.local/share/uv/tools/markitdown/bin"
if ! [[ -x "$bin/markitdown" ]] || ! "$bin/python" -c 'import pypdfium2,PIL,markitdown,numpy' 2>/dev/null; then
 if [[ ! -x "$base/env/bin/python" ]]; then uv venv --python 3.12 "$base/env"; fi
 bin="$base/env/bin"
 uv pip install --python "$bin/python" 'markitdown[all]==0.1.10' pillow pypdfium2 numpy
fi
ln -sfn "${bin:h}" "$base/runtime"
cp engine.py review.py cpfcheck.py forms.py quality.py vision "$base/"
chmod 700 "$base/vision"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
py="$base/runtime/bin/python"
"$py" testes.py
"$py" - "$tmp" <<'PY'
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
p=Path(sys.argv[1])
im=Image.new('RGB',(1600,400),'white')
ImageDraw.Draw(im).text((80,120),'Documento de teste 12345',font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',76),fill='black')
im.save(p/'foto.png')
im.save(p/'digitalizado.pdf')
PY
ulimit -c 0
if "$base/vision" "$tmp/foto.png" | grep -q 12345; then echo 'Apple Vision OK'; else echo 'Apple Vision indisponível no teste. Tesseract continua ativo.'; fi
for f in *.workflow; do
 plutil -lint "$f/Contents/Info.plist" "$f/Contents/document.wflow"
 plutil -extract actions.0.action.ActionParameters.COMMAND_STRING raw -o "$tmp/$f.zsh" "$f/Contents/document.wflow"
 zsh -n "$tmp/$f.zsh"
done
zsh "$tmp/Converter para Markdown.workflow.zsh" "$tmp/foto.png" "$tmp/digitalizado.pdf"
for f in foto digitalizado; do grep -q 12345 "$tmp/$f.md" || { echo 'Falha no teste de OCR'; exit 1; }; done
if [[ ${1:-} == --teste ]]; then echo 'Testes locais OK'; exit 0; fi
backup=$(mktemp -d "$HOME/Library/Markdown-backup.XXXXXXXX")
echo "Backup em $backup"
for f in *.workflow; do
 if [[ -d "$services/$f" ]]; then cp -R "$services/$f" "$backup/"; fi
 mkdir -p "$services/$f/Contents"
 cp "$f/Contents/"{document.wflow,Info.plist} "$services/$f/Contents/"
 touch "$services/$f"
done
if [[ ! -d "$services/Claude - send.workflow" && ! -d "$services/Claude - codeHere.workflow" ]]; then
 clean=n
elif [[ ${1:-} == --limpar ]]; then
 clean=s
else
 read "clean?Guardar em backup as ações Enviar para o Claude e Nova sessão do Claude Code aqui? [s/N] " || clean=n
fi
if [[ "$clean" == [sS] ]]; then
 for f in 'Claude - send.workflow' 'Claude - codeHere.workflow'; do
 if [[ -d "$services/$f" ]]; then mv "$services/$f" "$backup/"; echo "Guardado $f"; fi
 done
fi
/System/Library/CoreServices/pbs -update
echo 'Samuel OCR 4.0-alpha.2 instalado. No Finder, ative as duas ações em Ações Rápidas > Personalizar, se necessário.'
