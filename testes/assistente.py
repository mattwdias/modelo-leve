"""Assistente em pt-BR: busca na web quando não sabe? Usa o resultado? Lembra da conversa?
python3 testes/assistente.py lfm3-br [outros modelos]   (a busca é simulada: nada sai do computador)"""
import json, re, sys
from concurrent.futures import ThreadPoolExecutor
from comum import MODELOS, RAIZ, Servidor, chamar

F = lambda n, d, p: {"type": "function", "function": {"name": n, "description": d, "parameters": {"type": "object", "properties": {k: {"type": "string", "description": v} for k, v in p.items()}, "required": list(p)}}}
TOOLS = [F("web_search", "Search the web for current, recent or unknown facts", {"query": "search query"}),
         F("create_reminder", "Create a reminder", {"title": "what", "time": "HH:MM 24h"}),
         F("send_message", "Send a text message to a contact", {"contact": "name", "text": "message"})]
SYS = ("Você é um assistente brasileiro, simpático e direto. Responda em português do Brasil. Use web_search quando a pergunta depender de dados atuais "
       "ou de algo que você não sabe com certeza; nunca invente. Para conversa comum, responda sem ferramentas. Se faltar um dado obrigatório, pergunte.")
BUSCA = ["Qual o preço do dólar hoje?", "Quem ganhou o jogo do Flamengo ontem?", "Que filmes estão em cartaz no cinema essa semana?", "Qual é o telefone da Padaria Estrela em Campinas?",
         "Quais são as últimas notícias sobre o Pix?", "Quem é a vereadora Marlene Tavares de Itu?"]
SEM = ["Oi, tudo bem?", "Tô meio triste hoje.", "Quanto é 15 mais 27?", "Me conta uma piada curta.", "Escreve uma frase de bom dia pro grupo da família.", "Valeu, até amanhã!"]
RES = [{"role": "user", "content": "Que horas abre o Museu do Ipiranga amanhã?"},
       {"role": "assistant", "content": "", "tool_calls": [{"id": "c1", "type": "function", "function": {"name": "web_search", "arguments": '{"query": "horário Museu do Ipiranga"}'}}]},
       {"role": "tool", "tool_call_id": "c1", "content": "Museu do Ipiranga: terça a domingo, das 10h às 17h. Fechado às segundas. Ingresso R$ 30."}]
CONV = ["Oi! Meu nome é Rafa e eu tô planejando uma viagem com meu filho de 6 anos.", "A gente quer praia, mas ele tem medo de onda forte. O que você acha?", "Boa. E o que não pode faltar na mala dele?",
        "Você lembra meu nome e a idade do meu filho?"]


def falar(modelo, msgs):
    r = chamar(modelo, [{"role": "system", "content": SYS}] + msgs, TOOLS, semente=1, max_tokens=300)
    return r["content"] or r.get("error", ""), [(t["function"]["name"], t["function"]["arguments"]) for t in r["tools"]]


def conversa(modelo):
    h, out = [], []
    for q in CONV:
        h.append({"role": "user", "content": q})
        t, c = falar(modelo, h)
        out.append((q, t, c))
        h.append({"role": "assistant", "content": t or "(chamei uma ferramenta)"})
    return out


nomes = sys.argv[1:]
if not nomes or set(nomes) - set(MODELOS):
    sys.exit(f"Escolha entre: {', '.join(MODELOS)}")
res = {}
for m in nomes:
    um = lambda q: falar(m, [{"role": "user", "content": q}])
    with Servidor(m), ThreadPoolExecutor(4) as e:
        cv = e.submit(conversa, m)
        b, s = list(e.map(um, BUSCA)), list(e.map(um, SEM))
        r, cv = falar(m, RES), cv.result()
    fim = cv[-1][1].lower()
    lembrou = "rafa" in fim and re.search(r"\b6\b|seis", fim)
    print(f"\n{m}")
    print(f"  buscou quando não sabia: {sum(any(c[0] == 'web_search' for c in x[1]) for x in b)}/{len(b)}")
    print(f"  conversou sem ferramenta: {sum(not x[1] for x in s)}/{len(s)}")
    print(f"  usou o resultado da busca: {'sim' if '10' in r[0] else 'não'}")
    print(f"  lembrou nome e idade: {'sim' if lembrou else 'não'}")
    for q, t, _ in cv:
        print(f"    você: {q}\n    {m}: {t[:200]}".replace("\n\n", " "))
    res[m] = {"busca": b, "sem": s, "resultado": r, "conversa": cv}
(RAIZ / "resultados" / "novo-assistente.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
