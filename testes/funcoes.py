"""Chamada de função e português.
python3 testes/funcoes.py lfm3-br                      # casos novos, com a dica (o número do README)
python3 testes/funcoes.py lfm3-br spark --sem-dica
python3 testes/funcoes.py lfm3-br --pensa
python3 testes/funcoes.py lfm3-br --bateria portugues  # ou basica, dificil"""
import argparse, json, re
from concurrent.futures import ThreadPoolExecutor
import casos
from comum import MODELOS, RAIZ, TOOLS, Servidor, chamar, check

a = argparse.ArgumentParser()
a.add_argument("modelos", nargs="+", choices=list(MODELOS))
a.add_argument("--bateria", default="novos", choices=["novos", "basica", "dificil", "portugues"])
a.add_argument("--sem-dica", action="store_true")
a.add_argument("--pensa", action="store_true", help="liga o raciocínio")
a.add_argument("--temperatura", type=float, default=0.1, help="o fabricante do Spark recomenda 1.0")
a = a.parse_args()
lista = getattr(casos, a.bateria.upper())
linhas = []


def um(modelo, caso, semente):
    if a.bateria == "portugues":
        i, pergunta, certo = caso
        r = chamar(modelo, [{"role": "user", "content": pergunta}], pensa=a.pensa, temperatura=a.temperatura)
        return {"modelo": modelo, "id": i, "lang": "pt", "pass": bool(re.search(certo, r["content"].strip().lower())), **r}
    i, lingua, pedido, certo = caso
    msgs = ([] if a.sem_dica else [{"role": "system", "content": casos.DICA}]) + [{"role": "user", "content": pedido}]
    r = chamar(modelo, msgs, TOOLS, a.pensa, semente, temperatura=a.temperatura)
    return {"modelo": modelo, "id": i, "lang": lingua, "pass": check(certo, r), **r}


for m in a.modelos:
    vezes = 1 if a.pensa or a.bateria == "portugues" else 2
    with Servidor(m), ThreadPoolExecutor(4) as e:
        r = list(e.map(lambda x: um(m, *x), [(c, s) for c in lista for s in range(vezes)]))
    linhas += r
    print(f"\n{m}: {sum(x['pass'] for x in r)}/{len(r)} ({100 * sum(x['pass'] for x in r) / len(r):.0f}%)",
          *(f"{l} {sum(x['pass'] for x in r if x['lang'] == l)}/{sum(x['lang'] == l for x in r)}" for l in ("pt", "en") if any(x["lang"] == l for x in r)))
    for x in {x["id"]: x for x in r if not x["pass"]}.values():
        print("  errou", x["id"], "|", x.get("error") or [c["function"]["name"] + c["function"]["arguments"] for c in x["tools"]] or x["content"][:100].replace("\n", " "))
saida = RAIZ / "resultados" / "novo-funcoes.json"
saida.write_text(json.dumps(linhas, ensure_ascii=False, indent=1))
print(f"\nRespostas completas em {saida.relative_to(RAIZ)}")
