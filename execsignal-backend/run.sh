#!/usr/bin/env bash
# Start the ExecSignal dev server.
# Make sure you have activated your virtualenv and have a .env file present.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [ ! -f .env ]; then
    echo "ERROR: .env file not found. Copy .env.example to .env and fill in the required values."
    exit 1
fi

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
