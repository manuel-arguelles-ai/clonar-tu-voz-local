#!/usr/bin/env bash
# Instalación en macOS (Apple Silicon) y Linux. Uso: bash scripts/setup.sh
set -euo pipefail
cd "$(dirname "$0")/.."

PY=""
for c in python3.12 python3.13 python3.11 python3.10 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if (3,10)<=sys.version_info[:2]<=(3,13) else 1)'; then PY="$c"; break; fi
done
[ -n "$PY" ] || { echo "Necesitas Python 3.10–3.13. Instálalo (brew install python@3.12) y reintenta." >&2; exit 1; }

if [ "$(uname -s)" = "Darwin" ] && [ "$(uname -m)" = "arm64" ]; then EXTRA="mac"; else EXTRA="torch"; fi
echo ">> Python: $($PY --version) · extra: [$EXTRA]"
"$PY" -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e ".[$EXTRA]"
echo
echo ">> Listo. Activa el entorno con:  source .venv/bin/activate"
echo ">> Comprueba tu equipo con:        clonar-voz doctor"
