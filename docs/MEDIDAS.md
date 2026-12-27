# Medidas

MacBook Air M4, 16 GB, macOS 26.7.3, llama.cpp 1.0.0 (build 12359). Dezembro de 2026.

## Funções

16 pedidos escritos depois da instrução inicial, para não medir decoreba. Duas sementes sem raciocínio, uma com. Conta como certo só com as funções certas, todas elas, e os argumentos certos. Quando falta um dado ou nenhuma função serve, o certo é não chamar nada. O mesmo teste e as mesmas regras valem para todos.

| Modelo | Sem instrução | Com instrução | Com instrução e raciocínio | Tokens por resposta (com instrução → com raciocínio) |
|---|---|---|---|---|
| LFM3-1.7B-BR | 72% | **88%** | 94% | 36 → 162 |
| LFM3-1.7B | 66% | 81% | 94% | 50 → 387 |
| Spark-X2.6-1.7B | não medido | 28% | 56% (baixo) | 65 → 212 |
| LFM2.5-1.2B | 50% | 53% | não tem | 33 |
| LFM2.5-350M | 44% | 41% | não tem | 28 |

Respostas: `resultados/funcoes.json` e `resultados/funcoes-menores.json`.

A rodada anterior, sem instrução, com os casos básicos e difíceis (`resultados/funcoes-e-portugues.json`):

| Casos | LFM3-BR | LFM3 | Spark | Spark, raciocínio baixo |
|---|---|---|---|---|
| Básicos, português | 14/14 | 14/14 | 6/14 | 10/14 |
| Básicos, inglês | 12/14 | 11/14 | 12/14 | 12/14 |
| Difíceis, português | 10/16 | 7/16 | 5/16 | 9/16 |
| Difíceis, inglês | 6/8 | 5/8 | 3/8 | 6/8 |
| Perguntas curtas em português | 16/18 | 14/18 | 12/18 | 11/18 |

As perguntas curtas foram corrigidas de novo com a regra atual: a primeira recusava "O plural é **cidadãos**" por não ser uma palavra só. O campo `pass` do arquivo guarda a correção antiga.

**Tempo de uma chamada completa** do LFM3-BR na GPU: 0,96 a 1,17 s, em cinco pedidos, todos certos.

## Assistente

A busca é simulada: o teste só vê se o modelo pede `web_search`. São 6 perguntas que pedem busca, 6 conversas comuns, 1 resposta a partir de um resultado de busca e 1 conversa de 4 turnos.

| | LFM3-BR | LFM3 | Spark | LFM2.5-1.2B | LFM2.5-350M |
|---|---|---|---|---|---|
| Buscou quando devia | 6/6 | 6/6 | 0/6 | 0/6 | 3/6 |
| Conversou sem ferramenta | 6/6 | 6/6 | 6/6 | 6/6 | 5/6 |
| Usou o resultado | sim | sim | sim | não | sim |
| Lembrou nome e idade | sim | sim | sim | não | não |

O português do BR é bom, não perfeito: numa lista de mala de criança, sugeriu um "cabo de fone". Os dois LFM3 erraram o que é "enfiar o pé na jaca" em pergunta aberta.

## Velocidade no llama.cpp

Tokens por segundo, duas voltas em ordem alternada, com pausa e na bateria.

| Modelo | GPU, gera | GPU, lê | CPU (4 threads), gera | CPU, lê |
|---|---|---|---|---|
| LFM3-BR | 67–75 | 779–796 | 50 | 111–112 |
| LFM2.5-1.2B | 119 | 1.152–1.153 | 66–67 | 135–138 |
| LFM2.5-350M (Q8) | 217–218 | 4.005–4.022 | 182 | 1.519–1.534 |

LFM3 original (80) e Spark (70) foram medidos na GPU em outras horas. O Nanbeige4.3-3B fez 12,8 e saiu da disputa pela velocidade; a qualidade dele não foi testada.

**Memória** do processo na CPU, com contexto de 4 mil: LFM3-BR 2,3 GB, ou 1,3 GB com `--no-repack`; LFM2.5-1.2B 1,5 GB; LFM2.5-350M 0,9 GB.

## Outros motores

Uma volta, com até 160 tokens por resposta, LFM3 original (`resultados/motores-mac.json`):

| Motor | Conversa em português | E-mail em português | Conversa em inglês | JSON |
|---|---|---|---|---|
| llama.cpp Q4_K_M | 59 | 55 | 51 | 55 |
| MLX 4 bits | 94 | 94 | 94 | 92 |
| MLX 4 bits + DSpark | 70 | 94 | 75 | **217** |
| lfm3-metal, da Liquid | texto sem sentido | texto sem sentido | texto sem sentido | texto sem sentido |

Na segunda volta, com o Mac quente, llama.cpp e MLX caíram para 36–44 e 45–70.

O DSpark tenta adivinhar vários tokens de uma vez. Ajuda muito em texto previsível, como JSON, e pouco ou nada em conversa.

## Navegador

Chromium 156 com WebGPU, até 96 tokens por resposta, uma volta:

| Motor | Modelo | Conversa em português | E-mail em português | Conversa em inglês | JSON | Primeiro texto |
|---|---|---|---|---|---|---|
| wllama 4.1.0 | BR, Q4_K_M | 41 | 41 | 42 | 40 | 0,26 s |
| [kipina-llm](https://github.com/lipstick-turtleback/kipina-llm) (`14f0118`) + DSpark | original | 52 | 55 | 56 | 134 | 0,10 s |

O WebLLM não foi medido. Numa volta com o Mac cansado, o wllama caiu para uns 20.

O script da comparação de motores no Mac e a página do kipina não estão aqui: dependem de clones e ajustes locais. A página do wllama está em `navegador/`.
