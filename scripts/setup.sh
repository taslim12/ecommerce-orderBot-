#!/usr/bin/env bash
# ShopMind AI backend — Python 3.12.3 setup
set -euo pipefail

# Always run from backend/ (parent of scripts/), not scripts/
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ ! -f "$ROOT/pyproject.toml" ]]; then
  echo "ERROR: pyproject.toml not found in $ROOT"
  exit 1
fi

if ! command -v python3.12 &>/dev/null; then
  echo "python3.12 not found. Install Python 3.12.3 first."
  exit 1
fi

echo "Using: $(python3.12 --version)"
echo "Project: $ROOT"

rm -rf .venv

if python3.12 -m venv .venv 2>/dev/null; then
  echo "Created .venv with ensurepip."
else
  echo "ensurepip missing — creating venv without pip, then bootstrapping..."
  python3.12 -m venv .venv --without-pip
  curl -sS https://bootstrap.pypa.io/get-pip.py -o /tmp/get-pip.py
  .venv/bin/python /tmp/get-pip.py
fi

source .venv/bin/activate
echo "Active: $(python --version)"

pip install -e ".[dev]"
echo ""
echo "Setup complete. Run:"
echo "  source .venv/bin/activate"
echo "  pytest -q"
