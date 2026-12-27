// Mede o LFM3-BR em WebGPU com o wllama. ?arquivo=outro.gguf troca o modelo.
import { Wllama } from "@wllama/wllama";
const $ = (i) => document.getElementById(i), diz = (t) => ($("s").textContent = t);
const PEDIDOS = {
  conversa_pt: "Explique em um parágrafo como funciona uma geladeira.",
  email_pt: "Escreva um e-mail educado avisando um cliente que a entrega vai atrasar dois dias.",
  chat_en: "Explain in one paragraph how a refrigerator works.",
  json_en: "Return a JSON array with 5 fictional users, each with keys id, name, email, city.",
};
const arquivo = new URLSearchParams(location.search).get("arquivo") ?? "fabriciocarraro_LFM3-1.7B-BR-Q4_K_M.gguf";
let w;

async function pergunta(q, n) {
  const t0 = performance.now();
  let primeiro, texto = "", tempos;
  for await (const c of await w.createChatCompletion({ messages: [{ role: "user", content: q }], max_tokens: n, stream: true, cache_prompt: false,
    temperature: 0, top_k: 1, chat_template_kwargs: { enable_thinking: false } })) {
    const d = c.choices?.[0]?.delta?.content;
    if (d) { primeiro ??= performance.now(); texto += d; }
    tempos = c.timings ?? tempos;
  }
  return { tokensPorSegundo: +tempos?.predicted_per_second.toFixed(1), primeiroTextoMs: Math.round(primeiro - t0), texto };
}

$("b").onclick = async () => {
  $("b").disabled = true;
  try {
    if (!(await navigator.gpu?.requestAdapter())) throw new Error("Este navegador não tem WebGPU.");
    if (!w) {
      diz("Carregando o modelo");
      const r = await fetch(`/m/${arquivo}`);
      if (!r.ok || r.headers.get("content-type")?.includes("html")) throw new Error(`Não achei modelos/${arquivo}. Rode ./baixar.sh`);
      const novo = new Wllama({ default: "/wllama.wasm" });
      await novo.loadModel([await r.blob()], { n_ctx: 4096, n_parallel: 1, jinja: true });
      w = novo;
      await pergunta("Olá!", 8);
    }
    const out = {};
    for (const [k, q] of Object.entries(PEDIDOS)) { diz(`Medindo ${k}`); out[k] = await pergunta(q, 96); $("o").textContent = JSON.stringify(out, null, 1); }
    diz("Pronto");
  } catch (e) { diz(`Erro: ${e.message}`); }
  $("b").disabled = false;
};
