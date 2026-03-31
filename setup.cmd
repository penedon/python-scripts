@echo off
setlocal

REM Check if .venv exists; if not, create it
if not exist ".venv" (
    echo Creating Python virtual environment in .venv...
    python -m venv .venv
) else (
    call .venv\Scripts\activate
    echo Virtual environment .venv already exists.
)

REM Check if requirements.txt exists and install it
if exist "requirements.txt" (
    echo Installing requirements from requirements.txt...
    .venv\Scripts\python.exe -m pip install -r requirements.txt
) else (
    echo No requirements.txt found.
)

echo Setup completed.