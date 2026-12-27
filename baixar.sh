#!/usr/bin/env bash
# Baixa os modelos na versão testada e confere o arquivo. Sem nome, baixa só o escolhido.
# ./baixar.sh | ./baixar.sh spark | ./baixar.sh todos
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p modelos
LISTA="
lfm3-br bartowski/fabriciocarraro_LFM3-1.7B-BR-GGUF e2a494a9adc4e91c90327f7004e8946dc8e0ed2c fabriciocarraro_LFM3-1.7B-BR-Q4_K_M.gguf 2e86af586d6b5a93eb243bcab697db062d586084c08d9cff2181eeef51b5f9a6
lfm3 LiquidAI/LFM3-1.7B-GGUF cd0c74c575b5c416f3011b5b4c298077f26ca8c2 LFM3-1.7B-Q4_K_M.gguf 3793e1e6e2266919d6e015287221b41100175a98eddaba92e111aed3b05c93c4
spark bartowski/Spark-X2.6-1.7B-GGUF 0e47f40ee6ff7ee659cba5e2f1e6c1e2c763df87 Spark-X2.6-1.7B-Q4_K_M.gguf bf4d683c31668baa713ef98033b3f890f51131b5cc047946d4e974528b286fb3
spark-4b bartowski/Spark-X2.6-4B-GGUF 17682e38297a4510899b12a95ab3d8dcebc674e5 Spark-X2.6-4B-Q4_K_M.gguf 30b77e2ede85c37da7071048c91fcf47c3e8cbfad51971640530f8ba9753301a
lfm2.5-1.2b LiquidAI/LFM2.5-1.2B-Instruct-GGUF 8ed288026e23958ad9dfa92d53ed773a8eee7125 LFM2.5-1.2B-Instruct-Q4_K_M.gguf b1b3de114215d9507409a662a501a631095a479a419584e8a2ded6304b19b4f5
lfm2.5-350m LiquidAI/LFM2.5-350M-GGUF 657e078c94084481950a2d555a941481f715536b LFM2.5-350M-Q8_0.gguf be036a757295e550098b85e13f6af2735d0fa73b41e1156a40c7d8e8e32a5766
"
quer="${1:-lfm3-br}"; achou=
while read -r nome repo versao arquivo soma; do
  [ -n "$nome" ] || continue
  [ "$quer" = todos ] || [ "$quer" = "$nome" ] || continue
  achou=1; f="modelos/$arquivo"
  [ -f "$f" ] || { curl -fL -C - -o "$f.parte" "https://huggingface.co/$repo/resolve/$versao/$arquivo" && mv "$f.parte" "$f"; }
  if command -v sha256sum >/dev/null; then s=$(sha256sum "$f"); else s=$(shasum -a 256 "$f"); fi
  [ "${s%% *}" = "$soma" ] || { echo "Arquivo diferente do testado: $f (apague e baixe de novo)"; exit 1; }
  echo "ok $nome"
done <<< "$LISTA"
[ -n "$achou" ] || { echo "Não conheço '$quer'. Use: lfm3-br, lfm3, spark, spark-4b, lfm2.5-1.2b, lfm2.5-350m ou todos"; exit 1; }
