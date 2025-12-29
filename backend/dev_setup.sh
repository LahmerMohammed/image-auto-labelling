#!/usr/bin/env bash
set -euo pipefail

# Create and activate virtual environment under backend/.venv
cd "$(dirname "$0")"
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Run the Flask server
export FLASK_APP=app
export FLASK_ENV=development
flask run --host=0.0.0.0 --port=5000
