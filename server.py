"""Kilo AI Gateway MCP Server (stdio, zero external dependencies).

Exposes Kilo Code AI Gateway (https://ai-gateway.kilo.ai/api/v1) to Antigravity
as MCP tools with automatic fallback to local Ollama (http://127.0.0.1:11434).
Secrets are loaded strictly from the sibling .env file (never hardcoded or logged).
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "kilo-gateway-mcp", "version": "1.0.0"}
BASE_DIR = Path(__file__).resolve().parent


def _load_env(env_path: Path) -> None:
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


_load_env(BASE_DIR / ".env")

KILO_BASE_URL = os.environ.get("KILO_BASE_URL", "https://ai-gateway.kilo.ai/api/v1").rstrip("/")
KILO_DEFAULT_MODEL = os.environ.get("KILO_DEFAULT_MODEL", "kilo-auto/free")
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_DEFAULT_MODEL = os.environ.get("OLLAMA_DEFAULT_MODEL", "qwen2.5:1.5b")


def _get_kilo_key() -> str:
    return os.environ.get("KILO_API_KEY", "").strip()


def _http_json(
    url: str,
    method: str = "GET",
    payload: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = 60,
) -> dict[str, Any]:
    req_headers = {"User-Agent": "kilo-gateway-mcp/1.0"}
    if headers:
        req_headers.update(headers)
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        req_headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _call_kilo_chat(prompt: str, model: str, system: str, temperature: float) -> dict[str, Any]:
    api_key = _get_kilo_key()
    headers: dict[str, str] = {}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    messages: list[dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    body = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }
    return _http_json(f"{KILO_BASE_URL}/chat/completions", method="POST", payload=body, headers=headers, timeout=90)


def _call_ollama_chat(prompt: str, model: str, system: str) -> dict[str, Any]:
    messages: list[dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    body = {"model": model, "messages": messages, "stream": False}
    return _http_json(f"{OLLAMA_BASE_URL}/api/chat", method="POST", payload=body, timeout=90)


def _tool_kilo_chat(args: dict[str, Any]) -> str:
    prompt = str(args.get("prompt", "")).strip()
    if not prompt:
        return "Error: 'prompt' is required."
    model = str(args.get("model") or KILO_DEFAULT_MODEL).strip()
    system = str(args.get("system") or "").strip()
    temperature = float(args.get("temperature", 0.3))
    fallback_to_ollama = bool(args.get("fallback_to_ollama", True))

    try:
        res = _call_kilo_chat(prompt, model, system, temperature)
        choices = res.get("choices") or []
        content = choices[0].get("message", {}).get("content", "") if choices else ""
        used_model = res.get("model", model)
        usage = res.get("usage") or {}
        return json.dumps(
            {
                "provider": "kilo-ai-gateway",
                "model": used_model,
                "fallback_used": False,
                "usage": usage,
                "response": content,
            },
            ensure_ascii=False,
            indent=2,
        )
    except Exception as exc:
        err_msg = _safe_error(exc)
        if not fallback_to_ollama:
            return json.dumps({"provider": "kilo-ai-gateway", "error": err_msg, "fallback_used": False}, indent=2)
        try:
            ol = _call_ollama_chat(prompt, OLLAMA_DEFAULT_MODEL, system)
            content = ol.get("message", {}).get("content", "")
            return json.dumps(
                {
                    "provider": "ollama-local-fallback",
                    "model": OLLAMA_DEFAULT_MODEL,
                    "fallback_used": True,
                    "kilo_error": err_msg,
                    "response": content,
                },
                ensure_ascii=False,
                indent=2,
            )
        except Exception as ol_exc:
            return json.dumps(
                {
                    "provider": "none",
                    "fallback_used": True,
                    "kilo_error": err_msg,
                    "ollama_error": _safe_error(ol_exc),
                },
                indent=2,
            )


def _tool_kilo_list_models(args: dict[str, Any]) -> str:
    search = str(args.get("search") or "").strip().lower()
    free_only = bool(args.get("free_only", False))
    limit = max(1, min(int(args.get("limit", 40)), 200))
    headers: dict[str, str] = {}
    api_key = _get_kilo_key()
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    res = _http_json(f"{KILO_BASE_URL}/models", method="GET", headers=headers, timeout=30)
    models = res.get("data") or []
    ids: list[str] = []
    for item in models:
        mid = str(item.get("id", ""))
        if not mid:
            continue
        if free_only and ":free" not in mid and not mid.startswith("kilo-auto/free"):
            continue
        if search and search not in mid.lower():
            continue
        ids.append(mid)
    return json.dumps(
        {"total_matching": len(ids), "showing": min(len(ids), limit), "models": ids[:limit]},
        indent=2,
    )


def _tool_kilo_status(_args: dict[str, Any]) -> str:
    api_key = _get_kilo_key()
    status: dict[str, Any] = {
        "kilo_base_url": KILO_BASE_URL,
        "kilo_default_model": KILO_DEFAULT_MODEL,
        "kilo_key_configured": bool(api_key),
        "kilo_key_preview": f"{api_key[:6]}...{api_key[-4:]}" if len(api_key) > 12 else ("set" if api_key else "missing"),
        "kilo_reachable": False,
        "ollama_base_url": OLLAMA_BASE_URL,
        "ollama_default_model": OLLAMA_DEFAULT_MODEL,
        "ollama_reachable": False,
    }
    try:
        headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        res = _http_json(f"{KILO_BASE_URL}/models", headers=headers, timeout=15)
        status["kilo_reachable"] = True
        status["kilo_model_count"] = len(res.get("data") or [])
    except Exception as exc:
        status["kilo_error"] = _safe_error(exc)

    try:
        ol = _http_json(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        status["ollama_reachable"] = True
        status["ollama_models"] = [m.get("name") for m in (ol.get("models") or [])]
    except Exception as exc:
        status["ollama_error"] = _safe_error(exc)

    return json.dumps(status, indent=2)


def _safe_error(exc: Exception) -> str:
    if isinstance(exc, urllib.error.HTTPError):
        try:
            body = exc.read().decode("utf-8", errors="replace")[:300]
        except Exception:
            body = ""
        return f"HTTP {exc.code}: {exc.reason} {body}".strip()
    return f"{type(exc).__name__}: {exc}"


TOOLS: list[dict[str, Any]] = [
    {
        "name": "kilo_chat",
        "description": (
            "Send a prompt to Kilo Code AI Gateway (OpenAI-compatible /chat/completions) "
            "using models like kilo-auto/free, kilo-auto/frontier, anthropic/claude-sonnet-4.5, etc. "
            "Automatically falls back to local Ollama on error if enabled."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "User prompt to send."},
                "model": {
                    "type": "string",
                    "description": "Model ID (default: kilo-auto/free).",
                },
                "system": {"type": "string", "description": "Optional system instruction."},
                "temperature": {"type": "number", "description": "Sampling temperature (default 0.3)."},
                "fallback_to_ollama": {
                    "type": "boolean",
                    "description": "Fallback to local Ollama if Kilo fails (default true).",
                },
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "kilo_list_models",
        "description": "List models available on Kilo Code AI Gateway with optional search or free_only filter.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "search": {"type": "string", "description": "Case-insensitive substring filter."},
                "free_only": {"type": "boolean", "description": "Only return :free / kilo-auto/free models."},
                "limit": {"type": "integer", "description": "Max model IDs to return (default 40)."},
            },
        },
    },
    {
        "name": "kilo_status",
        "description": "Check Kilo AI Gateway connectivity, key configuration (masked), and local Ollama fallback status.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]

TOOL_HANDLERS = {
    "kilo_chat": _tool_kilo_chat,
    "kilo_list_models": _tool_kilo_list_models,
    "kilo_status": _tool_kilo_status,
}


def _send(msg: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main() -> None:
    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue

        req_id = req.get("id")
        method = req.get("method", "")
        params = req.get("params") or {}

        # Notifications have no id
        if req_id is None:
            continue

        if method == "initialize":
            _send(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": PROTOCOL_VERSION,
                        "capabilities": {"tools": {}},
                        "serverInfo": SERVER_INFO,
                    },
                }
            )
        elif method == "ping":
            _send({"jsonrpc": "2.0", "id": req_id, "result": {}})
        elif method == "tools/list":
            _send({"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            tool_name = params.get("name", "")
            tool_args = params.get("arguments") or {}
            handler = TOOL_HANDLERS.get(tool_name)
            if handler is None:
                _send(
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"},
                    }
                )
                continue
            try:
                text = handler(tool_args)
                _send(
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {"content": [{"type": "text", "text": text}], "isError": False},
                    }
                )
            except Exception as exc:
                _send(
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [{"type": "text", "text": f"Tool error: {_safe_error(exc)}"}],
                            "isError": True,
                        },
                    }
                )
        else:
            _send(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Method not found: {method}"},
                }
            )


if __name__ == "__main__":
    main()
