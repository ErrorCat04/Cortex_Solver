\
@echo off
python -m pip install -U pip
pip install -r requirements.txt
set PYTHONPATH=%CD%\src;%PYTHONPATH%
cd app
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
