#!/bin/bash

# Start Ollama in the background.
ollama serve &

# Record Process ID.
pid=$!

# Wait for Ollama port to open
echo "Waiting for Ollama API to be ready..."
while ! curl -s http://localhost:11434/api/tags > /dev/null; do
    sleep 1
done

echo "Ollama is ready!"

# Pull the model safely
echo "Pulling model phi3:latest..."
ollama pull phi3:latest

echo "Model ready. Serving..."

# Wait forever (keep container alive)
wait $pid