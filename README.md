# modelo-leve

Qual é o melhor modelo de linguagem pequeno para rodar **no próprio aparelho**, rápido, **conversando em português e inglês** e **chamando funções**? Este repositório guarda a resposta, as medidas e os testes para você repetir.

**A escolha, até aqui: [LFM3-1.7B-BR](https://huggingface.co/fabriciocarraro/LFM3-1.7B-BR)**, em 4 bits (Q4_K_M, 1,1 GB), sem raciocínio, no llama.cpp. É o LFM3-1.7B da Liquid AI com um ajuste para português do Brasil feito por Fabrício Carraro.

> Medido em dezembro de 2026, num MacBook Air M4 de 16 GB. **Ainda não foi testado em nenhum celular.**

## O que descobrimos

| | **LFM3-1.7B-BR** | LFM3-1.7B | Spark-X2.6-4B | Spark-X2.6-1.7B | LFM2.5-1.2B | LFM2.5-350M |
|---|---|---|---|---|---|---|
| Arquivo | 1,1 GB (Q4) | 1,1 GB (Q4) | 2,6 GB (Q4) | 1,1 GB (Q4) | 731 MB (Q4) | 379 MB (Q8) |
| Chama a função certa | **88%** | 81% | 75% | 28% | 53% | 41% |
| Busca na web quando não sabe | **6 de 6** | **6 de 6** | 4 de 6 | 0 de 6 | 0 de 6 | 3 de 6 |
| Lembra nome e idade ditos antes | **sim** | **sim** | **sim** | **sim** | não | não |
| Perguntas curtas em português | **16 de 18** | 14 de 18 | 12 de 18 | 12 de 18 | 8 de 18 | 6 de 18 |
| Tokens por segundo no M4, GPU | 67–75 | 80 | 34 | 70 | 119 | **217** |
| Tokens por segundo no M4, só CPU | 50 | não medido | 22 | não medido | 67 | **182** |

Todos sem raciocínio e com a mesma instrução inicial nas funções. São 16 pedidos (11 em português, 5 em inglês), duas vezes cada.

- **O ajuste brasileiro vale a pena.** O português sai mais natural, e o BR não deixou escapar a marca `</think>` no texto (0 de 30 respostas, contra 20 de 30 do original).
- **Benchmark famoso não decide.** O Spark ganha do LFM3 em código e agentes, em geral com raciocínio alto e em inglês. Aqui, com a maioria dos pedidos em português e sem raciocínio, o 1.7B muitas vezes só dizia que ia buscar, sem chamar a função. Na temperatura que o fabricante recomenda (1,0), o 1.7B foi de 28% para 38%, e o 4B ficou nos mesmos 75%.
- **Menor que isso ainda não dá.** O de 350M é rapidíssimo, mas errou 15 + 27 e inventou fatos. O de 1.2B recusou todas as buscas, mesmo com a ferramenta na mão.
- **O Spark de 4B é bem melhor que o de 1.7B, mas não passou o LFM3-BR**, mesmo com raciocínio baixo (81%). Tem a metade da velocidade e mais que o dobro da memória. O raciocínio alto não foi testado. Faz mais sentido no computador, para código e tarefas longas.

## Rodar

Precisa do [llama.cpp](https://github.com/ggml-org/llama.cpp) (testado na 1.0.0, build 12359) e do Python 3.9 ou mais novo, sem nenhum pacote.

```bash
brew install llama.cpp
./baixar.sh                               # só o escolhido (1,1 GB), na versão testada
python3 testes/funcoes.py lfm3-br         # ~1 min
python3 testes/assistente.py lfm3-br
```

Para comparar com os outros:

```bash
./baixar.sh todos                         # 7 GB
python3 testes/funcoes.py lfm3-br spark-4b lfm2.5-1.2b
testes/velocidade.sh
```

Para só conversar com ele:

```bash
llama-server -m modelos/fabriciocarraro_LFM3-1.7B-BR-Q4_K_M.gguf --jinja -ngl 99 -c 4096 \
  --temp 0.1 --top-k 50 --repeat-penalty 1.1 --chat-template-kwargs '{"enable_thinking":false}'
```

## A configuração

| O quê | Valor | Por quê |
|---|---|---|
| Raciocínio | desligado | sobe as funções para 94%, mas gasta uns 4 vezes mais tokens por resposta |
| Instrução inicial | `DICA`, em `testes/casos.py` | leva as funções de 72% para 88% |
| Contexto | 4 mil tokens | cabe em menos memória |
| Temperatura | 0,1 | função pede resposta estável |
| `--no-repack` | na CPU, com pouca memória | cai de 2,3 para 1,3 GB, sem perder velocidade no M4 (num celular pode perder) |

**Horário é com o código, não com o modelo.** "Dez pras oito" e "twenty to five" saem errados até com a instrução. O app deve converter.

## Onde ele deve caber

Estimativa pela memória medida no Mac, **sem teste em celular**:

| RAM do aparelho | O que usar |
|---|---|
| 6 GB ou mais | LFM3-1.7B-BR com folga |
| 4 GB | LFM3-1.7B-BR com `--no-repack`, apertado |
| 3 GB ou menos | nenhum destes atende bem: melhor um servidor |

O Spark-X2.6-4B usou 2,9 GB na CPU com `--no-repack` (5,3 GB sem). Nem uma versão mais leve resolve em celular: veja [Spark 4B mais leve](docs/MEDIDAS.md#spark-4b-mais-leve).

## Motores

| Onde | Motor | Tokens por segundo |
|---|---|---|
| Mac | llama.cpp | 67–75 (BR) |
| Mac | MLX 4 bits | 92–94 (original) |
| Mac | MLX + DSpark | 70–94 em conversa, 217 em JSON (original) |
| Navegador (WebGPU) | wllama | 41 (BR) |
| Navegador (WebGPU) | kipina-llm + DSpark | 52–56 em texto, 134 em JSON (original) |

São os números com o Mac descansado. Sob carga seguida, tudo cai bastante, às vezes pela metade. O kipina aceita no máximo 3.072 tokens de entrada. O motor `lfm3-metal`, da Liquid, só devolveu texto sem sentido neste M4.

Para medir no seu navegador, depois do `./baixar.sh`:

```bash
cd navegador
npm install
npm start          # http://localhost:5199
```

Os detalhes, as condições e o que deu errado estão em [docs/MEDIDAS.md](docs/MEDIDAS.md).

## O que falta

- Medir num Android de verdade, de preferência velho. É a pergunta principal, e o M4 não responde.
- Testar mais pedidos: 16 mostram diferenças grandes, não as pequenas.
- Rodar o BR no MLX e com DSpark.

## Licença dos modelos

Os modelos não estão aqui; o `baixar.sh` busca no Hugging Face. Os LFM usam a [LFM Open License](https://huggingface.co/LiquidAI/LFM3-1.7B/blob/main/LICENSE): uso comercial só para empresas com receita anual **abaixo de US$ 10 milhões**. O Spark é Apache 2.0.

## Onde fica cada coisa

```
baixar.sh        baixa os modelos na versão testada e confere o arquivo
testes/          casos.py (os pedidos), funcoes.py, assistente.py, velocidade.sh
navegador/       a página que mede em WebGPU
resultados/      todas as respostas que geraram as tabelas
docs/MEDIDAS.md  as medidas completas
```
