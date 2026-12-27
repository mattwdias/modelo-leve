// os dois cabeçalhos liberam o wllama com várias threads
export default {
  worker: { format: "es" },
  optimizeDeps: { exclude: ["@wllama/wllama"] },
  server: { port: 5199, strictPort: true, fs: { allow: [".."] }, headers: { "Cross-Origin-Opener-Policy": "same-origin", "Cross-Origin-Embedder-Policy": "credentialless" } },
};
