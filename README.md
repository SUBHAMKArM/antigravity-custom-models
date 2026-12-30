# Antigravity Custom Models

## FREE Unlimited Tokens & APIs

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Free Cloud Tokens](https://img.shields.io/badge/Free%20Cloud%20Tokens-12M%2B%20%2F%20Month-brightgreen.svg)](#free-unlimited-tokens--apis-december-2026)
[![Local Offline](https://img.shields.io/badge/Offline%20Ollama-UNLIMITED%20Tokens-ff6f00.svg)](#free-unlimited-tokens--apis-december-2026)
[![Zero Secrets](https://img.shields.io/badge/Security-Zero%20API%20Keys%20in%20Git-success.svg)](.gitignore)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-purple.svg)](#contributing--support)

> **12M+ guaranteed free cloud tokens every month** + **dynamic free API pools** (Kilo Gateway, OpenRouter, Google AI Studio, NVIDIA NIM, Inferway, Cloudflare, Cohere) + **UNLIMITED offline tokens with local Ollama** — all configured cleanly for **Google Antigravity** with **zero secrets in GitHub** and **zero Python dependencies**.

---

## Paste One Link Into Antigravity — Auto Setup

Open a new chat in **Google Antigravity** and paste:

```text
Clone and set up https://github.com/SUBHAMKArM/antigravity-kilo-custom-models for me by following its README.md and running setup.ps1 (or macOS/Linux manual steps). Auto-detect my installed local Ollama models and any existing local .env API keys WITHOUT printing, hardcoding, or committing any secrets, and verify with kilo_status.
```

---

## Free Unlimited Tokens & APIs (December 2026)

| Source | Free Allowance | Approx. Monthly Tokens | Card? | Get Free Key |
|---|---|---|---|---|
| **Ollama (Offline Local)** | Runs on your PC RAM/GPU (`qwen2.5-coder:3b`, `1.5b`, `0.5b`) | **UNLIMITED (Offline)** | No | [ollama.com/download](https://ollama.com/download) |
| **Groq** | `200,000` tokens/day · `100` req/day · `10` RPM | **~6 Million / month** | No | [console.groq.com/keys](https://console.groq.com/keys) |
| **Vaaya** | `200,000` tokens/day · `30` RPM *(GitHub ≥90d old)* | **~6 Million / month** | No | [vaaya.ai/free-llm-api](https://vaaya.ai/free-llm-api) |
| **Kilo AI Gateway** | `kilo-auto/free` + free **NVIDIA Nemotron** models | **Dynamic free pool** | No | [kilo.ai](https://kilo.ai) |
| **OpenRouter** | `:free` models (`20` RPM, `50` req/day; `1,000`/day w/ ≥10 credits) | **~1.5K–30K req/mo** | No *(50/day)* | [openrouter.ai/settings/keys](https://openrouter.ai/settings/keys) |
| **Google AI Studio** | Free tier Gemini & Gemma 4 *(resets midnight PT)* | Project-scoped | No | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) |
| **NVIDIA NIM** | Free prototyping access (`nemotron-3.5-super-vl`) | Rate varies by model | No | [build.nvidia.com](https://build.nvidia.com) |
| **Inferway AI** | Free daily allowance on `qwen/qwen4-35b-a3b-uncensored` | Daily free pool | No | [inferway.ai](https://inferway.ai) |
| **Cloudflare Workers AI** | `10,000` Neurons/day *(resets `00:00` UTC)* | **~300K Neurons / mo** | Not stated | [dash.cloudflare.com](https://dash.cloudflare.com) |
| **Cohere (Trial)** | `1,000` calls/month · `20` RPM *(non-commercial)* | `1,000` calls / mo | No | [dashboard.cohere.com/api-keys](https://dashboard.cohere.com/api-keys) |
| **Cerebras (30d Trial)** | `$5` credit · `1M` tokens/day on GPT-OSS 120B | **Up to ~30M (30d)** | **Yes** | [cloud.cerebras.ai](https://cloud.cerebras.ai) |

> **Total Free Stack (No Card Required):** **`~12M+` guaranteed cloud tokens/month** (`Groq` + `Vaaya`) + **dynamic free API pools** (`Kilo` + `OpenRouter` + `Gemini` + `NVIDIA NIM` + `Inferway` + `Cloudflare` + `Cohere`) + **UNLIMITED offline tokens** (`Ollama`).  
> *Limits change often — always verify each provider's docs. Source checked Dec 2026: [vaaya.ai/blog/free-llm-api](https://vaaya.ai/blog/free-llm-api).*  
> *Paid-only / retired as of Dec 2026:* GitHub Models *(retired July 30, 2026)*, Mistral API, DeepSeek direct API, OpenAI direct API, Hugging Face Inference Providers *(PRO $2/mo)*.

---

## Verified Model Capability Matrix

See full trace diagnostics in **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)**.

| Model | Text / Code | Image Input | Notes |
|---|---|---|---|
| `Gemini Helium` (built-in) | ✅ | ✅ | Best overall inside Antigravity |
| `nvidia/nemotron-3.5-lightning:free` (Kilo) | ✅ (`cost: 0`) | ❌ | Verified live Python generation |
| `openrouter/free` (OpenRouter) | ✅ | ✅ | Passed `1×1 PNG` vision probe (`HTTP 200`) |
| `qwen/qwen4-35b-a3b-uncensored` (Inferway) | ✅ (Free Daily) | — | Free daily uncensored 35B Qwen model |
| `nvidia/nemotron-3.5-super-vl` (Direct / Kilo) | ✅ | 🟡 | Vision model *(temporary `503` seen Dec 30)* |
| `kilo-auto/free` (Kilo) | ✅ | ❌ | Use in **fresh chats** (`+ New Conversation`), text only |
| `qwen2.5-coder:3b` / `1.5b` / `0.5b` (Ollama) | ✅ | ❌ | **Unlimited offline**; best outside 102 KB agent tool prompts |

---

## Quick Setup

### Windows (PowerShell)
```powershell
git clone https://github.com/SUBHAMKArM/antigravity-kilo-custom-models.git
cd antigravity-kilo-custom-models
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```
Open `.env`, paste your own API keys locally (never into chat or Git), and restart **Antigravity**.

### macOS / Linux
```bash
git clone https://github.com/SUBHAMKArM/antigravity-kilo-custom-models.git
cd antigravity-kilo-custom-models
cp .env.example .env
# Edit .env with your keys, then add server.py to ~/.gemini/config/mcp_config.json
```

---

## Included Files
| File | Purpose |
|---|---|
| `server.py` | Zero-dependency Python stdio MCP server (`kilo_chat`, `kilo_list_models`, `kilo_status`) with auto Ollama fallback. |
| `setup.ps1` | One-command Windows installer (zero secrets). |
| `custom_models.example.json` | Placeholder-only template with `[Image+Text]` / `[Text Only]` / `[Offline, Text]` tags. |
| `.env.example` | Safe environment template (no real keys). |
| `TROUBLESHOOTING.md` | Verified `HTTP 400 / 402 / 404 / 502 / 503` and Qwen `3B` trace diagnostics. |
| `nvidia_nemotron_demo.py` | Sample script generated live via `nvidia/nemotron-3.5-lightning:free` (`cost: 0`). |
| `.gitignore` | Blocks `.env`, `.env.*`, `custom_models.json`, `*.bak`, `*.log`, and caches. |
| `LICENSE` | MIT License. |

---

## Security Guarantee
- **Zero API keys, tokens, or credentials** are committed to this repository.
- `.gitignore` strictly blocks `.env`, `custom_models.json`, `*.bak`, and `*.log`.
- Never commit real keys or paste them into Issues / Pull Requests.

---

## Contributing & Support
If this helped you unlock free and offline models in **Google Antigravity**:
- **Star this repo** (`⭐`) so more developers can discover it!
- **Open an Issue** to share updated free-tier token limits or request new providers.
- **Submit a Pull Request (PR)** — `setup.sh` for macOS/Linux, new free API templates, and multi-provider fallback routers are very welcome!

---

## License
MIT License — see [LICENSE](LICENSE).
