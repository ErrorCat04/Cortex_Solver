#!/usr/bin/env bash
set -e
python -m pip install -U pip
pip install -r requirements.txt -f https://download.pytorch.org/whl/cpu/torch_stable.html || true
export PYTHONPATH="$PWD/src:$PYTHONPATH"
cd app
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
