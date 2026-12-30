# Troubleshooting & Known Limits (Verified Logs)

Real diagnostics from Antigravity proxy traces (`trace-*.jsonl`) and live endpoint tests — **no secrets or personal data included**.

## 1. `Qwen 2.5 Coder 3B` outputs tiny fake JSON instead of real code
- **Observed trace (`finish: ["stop"]`, `status: 200`, `11.8s`):**
  - `max_tokens: 65536` (did **not** hit an output limit).
  - Antigravity sent **`sys_chars: 102,429`** (`~25K+` tokens) + **`tools: 21`**.
  - A `3B` local model gets overwhelmed by the huge system prompt and tool schemas, so it hallucinates a fake JSON tool call (e.g. `MCP_1` / `MakeCAfeWebsiteTool`) and stops early.
- **How to make Qwen 2.5 Coder 3B write full code:**
  - **Best:** Run Qwen directly **without** Antigravity's 102 KB system prompt:
    - Terminal: `ollama run qwen2.5-coder:3b`
    - Or call `http://127.0.0.1:11434/api/chat` directly with a tiny system prompt (`"Output complete code directly. Do not call tools."`).
  - **Inside Antigravity:** Use a stronger cloud model (`Gemini Helium`, `NVIDIA Nemotron 3.5 Lightning Free`, or `OpenRouter Free`) for full agentic builds, and only use Qwen `3B` with explicit prompts like: `"Write a complete single-file index.html cafe website directly. Do not call any tools."`

## 2. `HTTP 400` on `kilo-auto/free` (`messages.1.content` / images)
- **Cause A (Long chats):** Conversations with `300+` messages (`~1.7 MB`) send structured list arrays that free upstream validators reject with `HTTP 400`.
  - **Fix:** Start **`+ New Conversation`**.
- **Cause B (Images):** Live probe returned `HTTP 400`: `"This model supports text input only. Remove the image."`
  - **Fix:** Send screenshots/images only to **`[Image+Text]`** models (`Gemini Helium`, `OpenRouter Free`, `CodingAPI`, or `NVIDIA Super VL` when healthy).

## 3. `HTTP 402` on `kilo-auto/frontier`
- **Cause:** `kilo-auto/frontier` requires paid credits (`balance: 0`).
- **Fix:** Use `kilo-auto/free` or `nvidia/nemotron-3.5-lightning:free` (`cost: 0`).

## 4. `HTTP 404` on `models/llama3`
- **Cause:** `llama3` is not pulled locally in Ollama.
- **Fix:** Run `ollama list` and match `externalModelName` in `custom_models.json` to an actually installed model tag.

## 5. `HTTP 502` timeout on local Ollama (`68s+`)
- **Cause:** Cold-loading a model into tight RAM while sending a `300+`-message chat history.
- **Fix:** Close heavy idle apps, start a fresh conversation, or use a smaller tag (`qwen2.5:1.5b` / `qwen2.5:0.5b`).

## 6. `HTTP 503` on NVIDIA `nemotron-3.5-super-vl`
- **Cause:** Temporary upstream error (`"content safety screening is temporarily unavailable"`).
- **Fix:** Retry later or switch to `OpenRouter Free [Image+Text]` / `Gemini Helium`.

## Live Verified Capability Matrix (`1×1 PNG` + text tests, Dec 30, 2026)
| Model | Text / Code | Image Input | Notes |
|---|---|---|---|
| `Gemini Helium` (built-in) | ✅ | ✅ | Best overall inside Antigravity |
| `nvidia/nemotron-3.5-lightning:free` (Kilo) | ✅ (`cost: 0`) | ❌ | Great free text/code fallback |
| `openrouter/free` (OpenRouter) | ✅ | ✅ | `HTTP 200` on image probe |
| `nvidia/nemotron-3.5-super-vl` (Kilo / Direct) | ✅ | 🟡 | Vision-capable; temporary `503` seen Dec 30 |
| `kilo-auto/free` (Kilo) | ✅ | ❌ | Use in fresh chats, text only |
| `kilo-auto/frontier` (Kilo) | 💳 `402` | — | Paid credits required |
| `qwen2.5-coder:3b` / `1.5b` / `0.5b` (Ollama) | ✅ | ❌ | Offline; best outside 102 KB agent prompts |
