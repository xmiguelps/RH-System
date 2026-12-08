set -e
cd "$(dirname "$0")"
python montar.py
powershell -NoProfile -ExecutionPolicy Bypass -File atualizar.ps1 -Entrada "$(cygpath -w "$PWD/TCC-corrigido-bruto.docx")" -SaidaDocx "$(cygpath -w "$PWD/TCC-corrigido.docx")" -SaidaPdf "$(cygpath -w "$PWD/TCC-corrigido.pdf")" 2>&1 | grep -E "paginas" || true
ls -la TCC-corrigido.docx TCC-corrigido.pdf
