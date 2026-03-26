#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

# Activate venv and run server on port 3030
source .venv/Scripts/activate
python server/server.py
