# Antigravity Custom Models

## Custom LLM Orchestration & Proxy Framework — FREE Unlimited Tokens & APIs

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Free Cloud Tokens](https://img.shields.io/badge/Free%20Cloud%20Tokens-12M%2B%20%2F%20Month-brightgreen.svg)](#free-unlimited-tokens--apis-december-2026)
[![Local Offline](https://img.shields.io/badge/Offline%20Ollama-UNLIMITED%20Tokens-ff6f00.svg)](#free-unlimited-tokens--apis-december-2026)
[![Zero Secrets](https://img.shields.io/badge/Security-Zero%20API%20Keys%20in%20Git-success.svg)](.gitignore)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-purple.svg)](#contributing--support)

> A **Custom LLM Orchestration & Proxy Framework** combining **12M+ guaranteed free cloud tokens every month** + **dynamic free API pools** (Kilo Gateway, OpenRouter, Google AI Studio, NVIDIA NIM, Inferway, Cloudflare, Cohere) + **UNLIMITED offline tokens with local Ollama** — configured safely for **Google Antigravity** with **zero secrets in GitHub** and **zero Python dependencies**.

### Architecture at a Glance
| Term | What It Does in This Setup |
|---|---|
| **Model Patching** | Safely injects the custom model dropdown into the standalone Electron Antigravity app via `antigravity-add-model` (with SHA-256 backup & `--restore`). |
| **Custom Model Integration / Dynamic Model Routing** | Loads third-party cloud APIs and local Ollama endpoints dynamically through `custom_models.json` and the local proxy/MCP server. |
| **Model Orchestration / Chaining** | Orders multiple cloud and offline fallback models together so you can switch or fall back cleanly without breaking your workflow. |
| **Custom LLM Orchestration & Proxy Framework** | The combined end-to-end ecosystem uniting patching, dynamic routing, MCP tools, and multi-model orchestration. |

---

## How It Works (Detailed End-to-End Architecture)

```text
User Prompt (Antigravity Desktop App)
          │
          ├─── Path 1: Native Model Dropdown (Uses antigravity-add-model Patch)
          │      └─ loader.js + customModelIpc.js + customPreload.js
          │            └─ Reads ~/.gemini/antigravity/custom_models.json (enc:... keys)
          │                  └─ Local Proxy (proxy.js + translators: openai / anthropic / google / ollama)
          │                        ├─► Cloud Free APIs (Kilo, OpenRouter, Groq, NVIDIA NIM, Inferway, Gemini...)
          │                        └─► Local Offline Ollama (http://localhost:11434 — UNLIMITED)
          │
          └─── Path 2: MCP Tool Bridge (Standalone Stdio Protocol — no app.asar patch needed for this path)
                 └─ ~/.gemini/config/mcp_config.json → server.py (JSON-RPC over stdio)
                       ├─► kilo_chat (calls Kilo AI Gateway; auto-falls back to local Ollama)
                       ├─► kilo_list_models (fetches live available models)
                       └─► kilo_status (health-checks Kilo Gateway + local Ollama)
```

### Step-by-Step Breakdown
1. **Model Patching (`antigravity-add-model`):**
   - `scripts/deploy.mjs` locates your **standalone Electron** Antigravity app (`app.asar`). It refuses to touch VS Code-based IDE builds (`app/out`).
   - Before modifying anything, it computes **SHA-256 fingerprints** and stores a clean original backup under `.antigravity-model-patch/backups/` so you can revert anytime with `node scripts/deploy.mjs --restore`.
   - It unpacks `app.asar`, injects modular patch files (`loader.js`, `customModelIpc.js`, `customPreload.js`, `modelStore.js`, `proxy.js`, `cryptoStore.js`), hooks `dist/preload.js`, updates `main` to `dist/loader.js`, repacks, verifies integrity, and performs an atomic swap.
2. **Custom Model Integration / Dynamic Model Routing (`custom_models.json`):**
   - All custom cloud and local models are declared in `~/.gemini/antigravity/custom_models.json` with `provider`, `apiUrl`, `externalModelName`, capability tags (`[Image+Text]`, `[Text Only]`, `[Offline, Text]`), and encrypted API keys (`enc:...`) copied from your local `.env`.
   - When you pick a model in the dropdown, `proxy.js` routes the request through the matching translator (`proxy/translators/openai.js`, `anthropic.js`, `google.js`, or `ollama.js`) so third-party APIs speak the exact format Antigravity expects.
3. **MCP Tool Bridge (`server.py`):**
   - Registered in `~/.gemini/config/mcp_config.json` as a zero-dependency Python **stdio MCP server**.
   - Exposes `kilo_chat`, `kilo_list_models`, and `kilo_status` directly inside chat without needing any API keys in `mcp_config.json` or Git.
4. **Model Orchestration & Offline Fallback:**
   - Cloud models (`Kilo Free Auto`, `NVIDIA Nemotron 3.5 Lightning Free`, `OpenRouter Free`, `Inferway Qwen4 35B`, etc.) handle heavy coding/vision tasks.
   - If a cloud API hits rate limits, network errors, or you go offline, **local Ollama** (`qwen2.5-coder:3b`, `qwen2.5:1.5b`, `qwen2.5:0.5b`) provides **unlimited offline fallback**.
5. **Security & Isolation:**
   - All raw API keys live strictly in local `.env` files (ignored by `.gitignore`).
   - Built-in Google Antigravity models stay untouched alongside your custom models; everything runs locally on your PC and talks only to the providers you configure.

---

## 2-Step Setup (Windows PowerShell)

> **Pick either Option A (automatic script) OR Option B (manual commands) — you do NOT need to do both.** Then finish with **Step 2**.  
> Always run PowerShell commands **one line at a time** (press `Enter` after each line). Never chain commands without `;` in Windows PowerShell 5.1.

### Step 1 — Option A (Recommended): Automatic All-in-One Script (`setup_all.ps1`)

Clone this repo (or download the repo ZIP and extract it), then run `setup_all.ps1`:

```powershell
git clone https://github.com/SUBHAMKArM/antigravity-custom-models.git
```

```powershell
cd antigravity-custom-models
```

```powershell
powershell -ExecutionPolicy Bypass -File .\setup_all.ps1
```

What `setup_all.ps1` does automatically (just answer `y` or `N` when prompted):
1. Creates `.env` from `.env.example` (never overwrites existing `.env`).
2. Registers `"kilo-gateway"` in `~/.gemini/config/mcp_config.json` (zero secrets).
3. Copies `custom_models.example.json` to `~/.gemini/antigravity/custom_models.json` only if missing.
4. *(Optional)* If you answer **`y`** for the **native Model Selection dropdown patch**, it checks `git`, `Node.js >= 22.12.0`, and `npm`, clones [`SUBHAMKArM/antigravity-add-model`](https://github.com/SUBHAMKArM/antigravity-add-model) (`Apache 2.0` fork), runs `npm ci --ignore-scripts`, `npm run build`, and `node scripts/deploy.mjs --check`, then asks whether Antigravity is closed before running `node scripts/deploy.mjs`.

> **If you used Option A and answered `y`, skip Option B completely — the dropdown patch is already done.**

---

### Step 1 — Option B (Manual Alternative — Only if NOT using Option A for the dropdown patch)

If you prefer running the dropdown patch commands manually instead of letting `setup_all.ps1` do it, run each line separately (standalone Electron Antigravity app only):

```powershell
git clone https://github.com/SUBHAMKArM/antigravity-add-model.git
```
```powershell
cd antigravity-add-model
```
```powershell
npm ci --ignore-scripts
```
```powershell
npm run build
```
```powershell
node scripts/deploy.mjs --check
```
```powershell
node scripts/deploy.mjs
```

---

### Step 2 (Final Step — After Option A or Option B): Paste This Prompt Into Antigravity

Open a new chat in **Google Antigravity** and paste:

```text
Configure my Antigravity custom models automatically and securely without printing, hardcoding, or committing any API keys:

1. Scan my local `.env` files for existing AI API keys (e.g. KILO_API_KEY, NVIDIA_API_KEY, OPENROUTER_API_KEY, CODINGAPI_API_KEY, INFERWAY_API_KEY, META_API_KEY, GROQ_API_KEY, VAAYA_API_KEY, GEMINI_API_KEY). Never print or log any secret values.
2. Check my installed local Ollama models via `http://127.0.0.1:11434/api/tags` (if Ollama is running).
3. Update `~/.gemini/antigravity/custom_models.json` (preserving any existing entries and saving a backup first) with:
   - All valid cloud APIs found in my `.env` files (use `qwen/qwen4-35b-a3b-uncensored` for Inferway's free daily uncensored model, `openrouter/free` for OpenRouter, `kilo-auto/free` and `nvidia/nemotron-3.5-lightning:free` for Kilo Gateway).
   - All locally installed Ollama models (`provider: "ollama"`, `http://localhost:11434/v1/chat/completions`).
   - Clear capability tags in `displayName`: `[Image+Text]`, `[Text Only]`, or `[Offline, Text]`.
4. Verify `.gitignore` excludes `.env`, `custom_models.json`, `*.bak`, and `*.log`.
5. Run `kilo_status` (and a lightweight `/models` check for each detected provider) and show me a clean status table with zero secrets exposed.
6. For EVERY API key that is MISSING from my `.env`, show me a table with the direct signup / API-key link so I can log in, copy my key, and paste it safely into my local `.env` file (never ask me to commit keys to Git):
   - Kilo AI Gateway: https://kilo.ai
   - Groq (~6M tokens/mo free): https://console.groq.com/keys
   - Vaaya (~6M tokens/mo free): https://vaaya.ai/free-llm-api
   - OpenRouter (:free models): https://openrouter.ai/settings/keys
   - Google AI Studio (Gemini): https://aistudio.google.com/apikey
   - NVIDIA NIM: https://build.nvidia.com
   - Inferway AI (free daily Qwen4 35B): https://inferway.ai
   - Cloudflare Workers AI: https://dash.cloudflare.com
   - Cohere (trial): https://dashboard.cohere.com/api-keys
   - Ollama (unlimited offline): https://ollama.com/download
```

---

## macOS / Linux Manual Setup

```bash
git clone https://github.com/SUBHAMKArM/antigravity-custom-models.git
cd antigravity-custom-models
cp .env.example .env
# Edit .env with your keys locally, then add server.py to ~/.gemini/config/mcp_config.json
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

## Included Files
| File | Purpose |
|---|---|
| `setup_all.ps1` | Merged Windows installer (Step 1 MCP + optional Step 2 dropdown patch with `git`, `Node >= 22.12.0`, and `npm` pre-checks). |
| `setup.ps1` | Standalone MCP-only Windows installer (zero secrets). |
| `server.py` | Zero-dependency Python stdio MCP server (`kilo_chat`, `kilo_list_models`, `kilo_status`) with auto Ollama fallback. |
| `custom_models.example.json` | Placeholder-only template with `[Image+Text]` / `[Text Only]` / `[Offline, Text]` tags. |
| `.env.example` | Safe environment template (no real keys). |
| `TROUBLESHOOTING.md` | Verified `HTTP 400 / 402 / 404 / 502 / 503` and Qwen `3B` trace diagnostics. |
| `nvidia_nemotron_demo.py` | Sample script generated live via `nvidia/nemotron-3.5-lightning:free` (`cost: 0`). |
| `.gitignore` | Blocks `.env`, `.env.*`, `custom_models.json`, `*.bak`, `*.log`, and caches. |
| `LICENSE` | MIT License. |

---

## Contributing & Support
If this helped you unlock free and offline models in **Google Antigravity**:
- **Star this repo** (`⭐`) so more developers can discover it!
- **Open an Issue** to share updated free-tier token limits or request new providers.
- **Submit a Pull Request (PR)** — `setup.sh` for macOS/Linux, new free API templates, and multi-provider fallback routers are very welcome!
- **Never include real API keys** in Issues, PRs, or commits.

---

## License & Attribution
- This repository (`server.py`, `setup.ps1`, `setup_all.ps1`, templates, docs): **MIT License** — see [LICENSE](LICENSE).
- Optional dropdown patch fork (`SUBHAMKArM/antigravity-add-model`): **Apache 2.0 License** (original upstream attribution preserved inside that fork).
