# Antigravity + Kilo Code AI Gateway & Offline Ollama Setup

A clean, **zero-secret**, **zero-dependency** setup to connect **Kilo Code AI Gateway** (`https://ai-gateway.kilo.ai/api/v1`) and **local offline Ollama models** to **Google Antigravity**.

Built so **any brand-new Antigravity user** can set everything up in ~2 minutes by just **copying the repo URL into Antigravity** (or running one command) — with **no API keys stored in GitHub**.

---

## Free AI API Keys & Verified Token Limits (December 2026)

> Combine **1–2 free cloud keys** with **local Ollama** for millions of free tokens per month plus unlimited offline fallback. Exact limits change frequently—always check each provider's linked docs.

| Provider | Get Free API Key (Link) | Free Tier Allowance | Approx. Monthly Tokens | Card? | Trains on Prompts? |
|---|---|---|---|---|---|
| **Kilo Code AI Gateway** | [kilo.ai](https://kilo.ai) · [Auth Docs](https://kilo.ai/docs/gateway/authentication) | `:free` & `kilo-auto/free` models *(dynamic pool; `OpenAI`-compatible)* | Varies by upstream free model | No | Depends on upstream model |
| **Groq** | [console.groq.com/keys](https://console.groq.com/keys) · [Limits](https://console.groq.com/docs/rate-limits) | `200,000` tokens/day, `100` req/day, `10` RPM, `8,000` TPM *(e.g. GPT-OSS 120B)* | **~6 Million / month** | No | No |
| **OpenRouter** | [openrouter.ai/settings/keys](https://openrouter.ai/settings/keys) · [Limits](https://openrouter.ai/docs/api-reference/limits) | `:free` models: `20` RPM, `50` req/day *(`1,000` req/day after one-time ≥10 credits)* | `~1,500`–`30,000` req/month | No *(for 50/day)* | Depends on free model provider |
| **Google AI Studio (Gemini)** | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) · [Limits](https://aistudio.google.com/docs/rate-limits) | Free tier on Gemini & Gemma 4 models *(project-scoped; resets midnight PT)* | Project-specific | No | Yes *(outside EEA/CH/UK)* |
| **Cloudflare Workers AI** | [dash.cloudflare.com](https://dash.cloudflare.com) · [Pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/) | `10,000` Neurons/day *(resets `00:00` UTC)* | **~300K Neurons / month** | Not stated | No |
| **Vaaya** | [vaaya.ai/free-llm-api](https://vaaya.ai/free-llm-api) | `200,000` tokens/day, `30` RPM *(GitHub account ≥90 days old)* | **~6 Million / month** | No | No |
| **Cohere** | [dashboard.cohere.com/api-keys](https://dashboard.cohere.com/api-keys) · [Limits](https://docs.cohere.com/docs/rate-limits) | Trial key: `1,000` API calls/month, `20` RPM *(non-commercial)* | `1,000` calls / month | No | Possibly *(opt-out available)* |
| **NVIDIA NIM** | [build.nvidia.com](https://build.nvidia.com) · [Docs](https://developer.nvidia.com/nim) | Free prototyping access *(rate varies by model; no production use)* | Varies per model | No | Yes *(trial terms)* |
| **Cerebras (Trial)** | [cloud.cerebras.ai](https://cloud.cerebras.ai) · [Limits](https://inference-docs.cerebras.ai/support/rate-limits) | `$5` trial credit *(30 days)*; `1M` tokens/day on GPT-OSS 120B | **Up to ~30M (30-day trial)** | **Yes** | No |
| **Ollama (Offline Local)** | [ollama.com/download](https://ollama.com/download) | Runs locally on your PC RAM/GPU (`qwen2.5-coder:3b`, `qwen2.5:1.5b`, `0.5b`) | **Unlimited (offline)** | No | **No (100% local)** |

> **Combined stack (no card required):** Stacking **Groq (`~6M/mo`) + Vaaya (`~6M/mo`)** gives **`~12 Million` guaranteed free tokens/month**, plus bonus free pools from **OpenRouter `:free` + Google AI Studio + Kilo `kilo-auto/free` + Cloudflare (`300K Neurons/mo`) + Cohere (`1,000 calls/mo`) + NVIDIA NIM**, plus **unlimited offline tokens via Local Ollama**. *(If you also add a card for Cerebras's 30-day trial, that adds up to ~30M extra tokens for 30 days.)*  
> **No free API tier as of Dec 2026:** GitHub Models *(retired July 30, 2026)*, Mistral API, DeepSeek direct API, Hugging Face Inference Providers *(PRO gets $2/mo)*, and OpenAI direct API are paid-only.  
> *Source checked December 2026:* [vaaya.ai/blog/free-llm-api](https://vaaya.ai/blog/free-llm-api) and each provider's official docs above.

---

## Option A: Paste Just the Link Into Antigravity (Fastest for New Users)

Open a new chat in **Google Antigravity** and paste:

```text
Clone and set up https://github.com/SUBHAMKArM/antigravity-kilo-custom-models for me by following its README.md and running setup.ps1 (or macOS/Linux manual steps). Never hardcode, print, or commit any API keys — point me to .env so I can paste my KILO_API_KEY locally, detect my installed Ollama models, and verify with kilo_status.
```

---

## Option B: Full One-Prompt Setup (Works Even Without Cloning)

```text
Set up Kilo Code AI Gateway MCP and local offline Ollama models in my Antigravity workspace without hardcoding, printing, or committing any API keys:

1. Clone https://github.com/SUBHAMKArM/antigravity-kilo-custom-models into a local folder (e.g. ~/.gemini/antigravity/scratch/kilo-gateway-mcp).
   If git is unavailable, create the folder manually with:
   - `.gitignore` ignoring `.env`, `.env.*` (except `!.env.example`), `custom_models.json`, `*.bak`, `*.log`, `__pycache__/`, `.venv/`.
   - `.env.example` with placeholders:
     KILO_API_KEY=your_kilo_api_key_here
     KILO_BASE_URL=https://ai-gateway.kilo.ai/api/v1
     KILO_DEFAULT_MODEL=kilo-auto/free
     OLLAMA_BASE_URL=http://127.0.0.1:11434
     OLLAMA_DEFAULT_MODEL=qwen2.5:1.5b
   - Zero-dependency Python stdio MCP server `server.py` exposing `kilo_chat` (calls Kilo AI Gateway `/chat/completions` with automatic fallback to local Ollama `/api/chat`), `kilo_list_models`, and `kilo_status`.

2. On Windows, run `setup.ps1` (or on macOS/Linux copy `.env.example` to `.env` and register `"kilo-gateway"` in `~/.gemini/config/mcp_config.json` with `"command": "python"` and `"args": ["<full path>/server.py"]`). Never put API keys inside `mcp_config.json`.

3. Check my installed local Ollama models via `http://127.0.0.1:11434/api/tags` (if Ollama is running) and tell me how to update `OLLAMA_DEFAULT_MODEL` in `.env` (and optional `~/.gemini/antigravity/custom_models.json` if I use a custom-models addon).

4. Do NOT ask me to paste my API key into chat. Instead, point me to `.env` so I can paste my `KILO_API_KEY` locally, then run a quick `kilo_status` check and verify `.gitignore` excludes `.env` and `custom_models.json`.
```

---

## Option C: Manual Quick Setup (Windows PowerShell)

```powershell
git clone https://github.com/SUBHAMKArM/antigravity-kilo-custom-models.git
cd antigravity-kilo-custom-models
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

Then:
1. Open `.env` and replace `your_kilo_api_key_here` with your key from [kilo.ai](https://kilo.ai).
2. Restart **Antigravity** (or refresh **Settings → MCP Servers**).
3. Test in chat: *"Run `kilo_status` to check Kilo AI Gateway and local Ollama."*

---

## Option D: macOS / Linux Manual Setup

```bash
git clone https://github.com/SUBHAMKArM/antigravity-kilo-custom-models.git
cd antigravity-kilo-custom-models
cp .env.example .env
# Edit .env and add your KILO_API_KEY
```

Merge this entry into `~/.gemini/config/mcp_config.json`:

```json
{
  "mcpServers": {
    "kilo-gateway": {
      "command": "python3",
      "args": ["/absolute/path/to/antigravity-kilo-custom-models/server.py"]
    }
  }
}
```

---

## Included Files
| File | Purpose |
|---|---|
| `server.py` | Zero-dependency Python stdio MCP server (`kilo_chat`, `kilo_list_models`, `kilo_status`) with automatic Ollama fallback. |
| `setup.ps1` | One-command Windows setup script (creates `.env`, registers MCP server safely without secrets). |
| `.env.example` | Safe environment variable template (placeholders only). |
| `custom_models.example.json` | Optional template for custom-models dropdown addons (placeholders + local Ollama tags). |
| `.gitignore` | Blocks `.env`, `.env.*`, `custom_models.json`, `*.bak`, `*.log`, and caches. |
| `LICENSE` | MIT License. |

---

## Security & Important Notes
- **Zero secrets in Git:** Never commit `.env`, `custom_models.json`, `*.bak`, or `*.log`. Always paste API keys locally into `.env` — never into public chat logs or GitHub commits.
- **Native Model Dropdown:** Antigravity's built-in model picker does **not** load third-party APIs via MCP. `kilo-gateway` exposes callable MCP tools inside chat (`kilo_chat`, `kilo_list_models`, `kilo_status`). For a full IDE model picker dropdown, install the **Kilo Code** extension (`kilocode.kilo-code`) inside Antigravity IDE or VSCodium.
- **Offline Fallback:** Install [Ollama](https://ollama.com) and pull a model (e.g. `ollama pull qwen2.5:1.5b` or `ollama pull qwen2.5-coder:3b`) so `kilo_chat` falls back automatically if Kilo is unreachable.

---

## License
MIT License — see [LICENSE](LICENSE).
