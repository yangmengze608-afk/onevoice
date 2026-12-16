#!/bin/zsh
# Start the shared local Spark server exactly as used in this project (llama.cpp b12556, Metal).
# Usage: ./repro/start_spark.sh /path/to/llama-server /path/to/Spark-X2.6-4B-Q4_K_M.gguf
set -eu
BIN="$1"; MODEL="$2"
echo "91cb2811aebb47ac916aa619d27d4cdd7f4143106b7917accb8ead4cd7f5cbd9  $MODEL" | shasum -a 256 -c -
exec "$BIN" -m "$MODEL" --host 127.0.0.1 --port 8090 --alias spark-x2.6-4b-q4km -ngl 99 -c 8192 -np 1 --jinja \
  --chat-template-kwargs '{"enable_thinking":false}' --no-webui --metrics
# The project server additionally used --load-mode mmap+mlock under memory pressure; it is optional.
