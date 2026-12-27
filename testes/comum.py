"""O que os testes dividem: modelos, servidor do llama.cpp, ferramentas e correção."""
import json, os, subprocess, sys, time, unicodedata, urllib.error, urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA = Path(os.environ.get("MODELOS", RAIZ / "modelos"))
# nome: (arquivo, repeat_penalty)
MODELOS = {
    "lfm3-br": ("fabriciocarraro_LFM3-1.7B-BR-Q4_K_M.gguf", 1.1),
    "lfm3": ("LFM3-1.7B-Q4_K_M.gguf", 1.1),
    "spark": ("Spark-X2.6-1.7B-Q4_K_M.gguf", 1.0),
    "spark-4b": ("Spark-X2.6-4B-Q4_K_M.gguf", 1.0),
    "lfm2.5-1.2b": ("LFM2.5-1.2B-Instruct-Q4_K_M.gguf", 1.05),
    "lfm2.5-350m": ("LFM2.5-350M-Q8_0.gguf", 1.05),
}
PORTA = 18231


class Servidor:
    """with Servidor("lfm3-br"): sobe o llama-server e derruba no fim."""

    def __init__(self, modelo):
        self.arquivo = PASTA / MODELOS[modelo][0]
        if not self.arquivo.exists():
            sys.exit(f"Falta {self.arquivo}. Rode ./baixar.sh {modelo}")

    def __enter__(self):
        self.p = subprocess.Popen(["llama-server", "-m", str(self.arquivo), "--host", "127.0.0.1", "--port", str(PORTA), "--jinja",
                                   "-ngl", "99", "-c", "16384", "-np", "4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(120):
            if self.p.poll() is not None:
                sys.exit(f"O llama-server fechou. A porta {PORTA} está ocupada?")
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORTA}/health", timeout=2)
                return self
            except OSError:
                time.sleep(0.5)
        self.__exit__()
        sys.exit("O llama-server não respondeu.")

    def __exit__(self, *_):
        self.p.terminate()
        self.p.wait()


def fn(n, d, props, req):
    return {"type": "function", "function": {"name": n, "description": d, "parameters": {
        "type": "object", "properties": props, "required": req}}}


S = {"type": "string"}
TOOLS = [
    fn("get_weather", "Get the current weather for a city", {"city": S}, ["city"]),
    fn("create_reminder", "Create a reminder", {"title": S, "time": {"type": "string", "description": "24h HH:MM"}}, ["title", "time"]),
    fn("send_message", "Send a text message to a contact", {"contact": S, "text": S}, ["contact", "text"]),
    fn("convert_currency", "Convert an amount between currencies", {
        "amount": {"type": "number"}, "from": {"type": "string", "description": "ISO code"},
        "to": {"type": "string", "description": "ISO code"}}, ["amount", "from", "to"]),
    fn("search_products", "Search store products", {
        "query": S, "max_price": {"type": "number"}, "sort": {"type": "string", "enum": ["price", "rating"]}}, ["query"]),
]


def norm(s):
    s = unicodedata.normalize("NFD", str(s).lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def chamar(modelo, mensagens, ferramentas=None, pensa=False, semente=0, max_tokens=None, temperatura=0.1):
    corpo = {"messages": mensagens, "temperature": temperatura, "top_p": 0.95 if temperatura == 1 else 1.0, "repeat_penalty": MODELOS[modelo][1], "seed": semente,
             "max_tokens": max_tokens or (2048 if pensa else 500), "chat_template_kwargs": {"enable_thinking": pensa}}
    if temperatura != 1:
        corpo["top_k"] = 50
    if pensa and modelo.startswith("spark"):
        corpo["chat_template_kwargs"]["reasoning_effort"] = "low"
    if ferramentas:
        corpo["tools"] = ferramentas
    req = urllib.request.Request(f"http://127.0.0.1:{PORTA}/v1/chat/completions", json.dumps(corpo).encode(), {"Content-Type": "application/json"})
    t = time.time()
    try:
        r = json.load(urllib.request.urlopen(req, timeout=300))
    except urllib.error.HTTPError as e:
        return {"error": e.read().decode()[:300], "secs": round(time.time() - t, 2), "content": "", "tools": []}
    m = r["choices"][0]["message"]
    return {"secs": round(time.time() - t, 2), "content": m.get("content") or "", "tools": m.get("tool_calls") or [],
            "finish": r["choices"][0]["finish_reason"], "tokens": r["usage"]["completion_tokens"]}


def check(expected, r):
    if "error" in r:
        return False
    got = []
    for c in r["tools"]:
        try:
            got.append((c["function"]["name"], json.loads(c["function"]["arguments"])))
        except ValueError:
            return False
    if len(got) != len(expected):
        return False
    for n, args in expected:
        def ok(g):
            for k, v in args.items():
                x = g[1].get(k)
                if isinstance(v, (int, float)):
                    if isinstance(x, bool) or not isinstance(x, (int, float)) or x != v:
                        return False
                elif x is None or norm(v) not in norm(x):
                    return False
            return g[0] == n
        hit = next((g for g in got if ok(g)), None)
        if not hit:
            return False
        got.remove(hit)
    return True
