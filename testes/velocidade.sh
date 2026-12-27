#!/usr/bin/env bash
# Tokens por segundo na placa de vídeo e só na CPU. Pausa entre medidas: o MacBook Air esquenta e cai.
# testes/velocidade.sh [arquivo.gguf ...]
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -gt 0 ] || set -- modelos/*.gguf
for volta in 1 2; do for f in "$@"; do
  echo "== volta $volta: $(basename "$f")"
  echo "GPU"; llama-bench -m "$f" -ngl 99 -p 512 -n 128 -r 1 2>/dev/null | grep -E 'pp512|tg128' || echo "falhou"; sleep 6
  echo "CPU"; llama-bench -m "$f" -dev none -ngl 0 -t 4 -p 256 -n 32 -r 1 2>/dev/null | grep -E 'pp256|tg32' || echo "falhou"; sleep 6
done; done
