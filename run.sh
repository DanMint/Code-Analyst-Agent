#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")"

VENV="myenv"
CHAT_MODEL="qwen3-coder:30b"
EMBEDDING_MODEL="nomic-embed-text"

echo "Starting Code Analyst Agent..."

# Check prerequisites
if ! command -v python3 &> /dev/null; then
    echo "Error: Python3 is not installed."
    exit 1
fi

if ! command -v ollama &> /dev/null; then
    echo "Error: Ollama is not installed."
    echo "Visit https://ollama.com/download"
    exit 1
fi

# Create virtual environment
if [ ! -d "$VENV" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV"
fi

# Activate virtual environment
source "$VENV/bin/activate"

# Install project dependencies
echo "Installing requirements..."
python -m pip install -r requirements.txt

# Clean up Ollama if started by this script
OLLAMA_PID=""

cleanup() {
    if [ -n "$OLLAMA_PID" ]; then
        kill "$OLLAMA_PID" 2>/dev/null || true
    fi
}

trap cleanup EXIT

# Check if Ollama is running
if ! ollama list &> /dev/null; then
    echo "Starting Ollama server..."

    ollama serve > "$VENV/ollama.log" 2>&1 &
    OLLAMA_PID=$!

    for attempt in {1..30}; do
        if ollama list &> /dev/null; then
            break
        fi
        sleep 1
    done

    if ! ollama list &> /dev/null; then
        echo "Error: Ollama failed to start."
        exit 1
    fi
fi

# Download missing models
for model in "$CHAT_MODEL" "$EMBEDDING_MODEL"; do
    if ! ollama show "$model" &> /dev/null; then
        echo "Downloading $model..."
        ollama pull "$model"
    fi
done

# Launch application
echo "Launching Code Analyst Agent..."

python -m streamlit run app.py \
    --server.address 127.0.0.1