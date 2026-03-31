#!/bin/bash

set -euo pipefail

# Check if .venv exists; if not, create it
if [ ! -d ".venv" ]; then
    echo "Creating Python virtual environment in .venv..."
    python -m venv .venv
else
    source .venv/Scripts/activate
    echo "Virtual environment .venv already exists."
fi

# Check if requirements.txt exists and install it
if [ -f "requirements.txt" ]; then
    echo "Installing requirements from requirements.txt..."
    .venv/Scripts/python -m pip install -r requirements.txt
else
    echo "No requirements.txt found."
fi

echo "Setup completed."