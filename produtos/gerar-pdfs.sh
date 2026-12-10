#!/bin/sh
# Gera PDFs dos e-books e capas PNG para o site. Uso: sh produtos/gerar-pdfs.sh
C="/c/Program Files/Google/Chrome/Application/chrome.exe"
B="C:/Users/meyer/NeuroFoco"
for f in "$B"/produtos/fontes/0*.html; do n=$(basename "$f" .html)
  "$C" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 --print-to-pdf="$B/produtos/pdf/$n.pdf" "file:///$f" 2>/dev/null
  "$C" --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=8000 --window-size=794,1123 --screenshot="$B/site/img/capa-$n.png" "file:///$f" 2>/dev/null
done
