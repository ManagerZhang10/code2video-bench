"""Minimal model client: OpenAI-compatible chat, Anthropic Messages, and the Claude Code CLI.

Models are declared in bench/models.yaml (and optionally bench/models.local.yaml, which is git-ignored and
overrides entries field by field, e.g. to route through your own gateway). Each entry:

    provider: openai | anthropic | claude-cli
    model: <model id sent to the API>
    base_url_env: env var holding the base URL      (openai/anthropic; default OPENAI_BASE_URL / ANTHROPIC_BASE_URL)
    api_key_env: env var holding the key            (default OPENAI_API_KEY / ANTHROPIC_API_KEY)
    max_tokens: output cap (default 32768)
    max_tokens_field: max_tokens | max_completion_tokens   (openai only)
    extra: dict merged into the request body
    vision: false  -> the agent loop sends text feedback only
    label: display name
"""
import base64, json, os, subprocess, time, urllib.error, urllib.request
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
RETRY = {408, 409, 425, 429, 500, 502, 503, 504, 529}


def registry() -> dict:
    reg = yaml.safe_load((HERE / "models.yaml").read_text())["models"]
    local = HERE / "models.local.yaml"
    if local.exists():
        for tag, over in (yaml.safe_load(local.read_text()) or {}).get("models", {}).items():
            reg[tag] = {**reg.get(tag, {}), **over}
    return reg


def _img_b64(path: str) -> str:
    return base64.b64encode(Path(path).read_bytes()).decode()


def _post(url: str, body: dict, headers: dict, timeout: float) -> tuple[dict, dict]:
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read()), {k.lower(): v for k, v in r.headers.items()}


def _openai(cfg, text_parts, images, system, timeout):
    base = os.environ.get(cfg.get("base_url_env", "OPENAI_BASE_URL"), "https://api.openai.com/v1").rstrip("/")
    key = os.environ[cfg.get("api_key_env", "OPENAI_API_KEY")]
    content = [{"type": "text", "text": "".join(text_parts)}]
    content += [{"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{_img_b64(p)}"}} for p in images]
    body = {"model": cfg["model"], "messages": ([{"role": "system", "content": system}] if system else []) +
            [{"role": "user", "content": content if images else content[0]["text"]}],
            cfg.get("max_tokens_field", "max_tokens"): cfg.get("max_tokens", 32768), **cfg.get("extra", {})}
    r, h = _post(base + "/chat/completions", body, {"Authorization": f"Bearer {key}"}, timeout)
    ch, u = r["choices"][0], r.get("usage") or {}
    if ch.get("finish_reason") == "length":
        raise RuntimeError("finish_reason=length (output hit max_tokens)")
    usage = {"input_tokens": u.get("prompt_tokens"), "output_tokens": u.get("completion_tokens"),
             "reasoning_tokens": (u.get("completion_tokens_details") or {}).get("reasoning_tokens")}
    return ch["message"].get("content") or "", usage, _cost(cfg, usage, h)


def _anthropic(cfg, text_parts, images, system, timeout):
    base = os.environ.get(cfg.get("base_url_env", "ANTHROPIC_BASE_URL"), "https://api.anthropic.com").rstrip("/").removesuffix("/v1")
    key = os.environ[cfg.get("api_key_env", "ANTHROPIC_API_KEY")]
    content = [{"type": "text", "text": "".join(text_parts)}]  # text first, then images (same order as the published runs)
    content += [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": _img_b64(p)}} for p in images]
    body = {"model": cfg["model"], "max_tokens": cfg.get("max_tokens", 32768), "messages": [{"role": "user", "content": content}],
            **({"system": system} if system else {}), **cfg.get("extra", {})}
    r, h = _post(base + "/v1/messages", body, {"x-api-key": key, "anthropic-version": "2023-06-01"}, timeout)
    if r.get("stop_reason") == "max_tokens":
        raise RuntimeError("stop_reason=max_tokens (output hit max_tokens)")
    u = r.get("usage") or {}
    usage = {"input_tokens": u.get("input_tokens"), "output_tokens": u.get("output_tokens"), "reasoning_tokens": None}
    return "".join(b.get("text", "") for b in r["content"] if b.get("type") == "text"), usage, _cost(cfg, usage, h)


def _claude_cli(cfg, text_parts, images, system, timeout):
    """Claude Code in print mode, no MCP, no settings. With images it gets only the Read tool to look at them."""
    text = "".join(text_parts)
    tools = ["--tools", ""]
    if images:
        text += "\n\n" + "\n".join(f"关键帧拼图文件：{p}（请先用 Read 工具查看这张图）" for p in images)
        tools = ["--tools", "Read", "--permission-mode", "bypassPermissions", "--max-turns", "4"]
    env = {k: v for k, v in os.environ.items() if not k.startswith("ANTHROPIC_")}  # use the logged-in Claude account
    r = subprocess.run(["claude", "-p", text, "--model", cfg["model"], "--system-prompt", system, *tools,
                        "--setting-sources", "", "--strict-mcp-config", "--output-format", "json"],
                       capture_output=True, text=True, timeout=timeout, env=env, stdin=subprocess.DEVNULL,
                       cwd=str(Path(images[0]).parent) if images else "/tmp")
    d = json.loads(r.stdout)
    if d.get("is_error"):
        raise RuntimeError(str(d.get("result"))[:300])
    u = d.get("usage", {})
    return d["result"], {"input_tokens": u.get("input_tokens"), "output_tokens": u.get("output_tokens"),
                         "reasoning_tokens": None}, float(d.get("total_cost_usd") or 0)


def _agy_cli(cfg, text_parts, images, system, timeout):
    """Antigravity CLI in print mode. With images it reads the contact sheet via read_file."""
    parts = ([system, "\n\n"] if system else []) + list(text_parts)
    text = "".join(parts)
    cmd = ["agy", "-p", text, "--model", cfg["model"], "--output-format", "json",
           "--disable-slash-commands", "--new-project", "--print-timeout", f"{int(timeout)}s"]
    if images:
        text += "\n\n" + "\n".join(f"关键帧拼图文件：{p}（请先用 read_file 工具查看这张图，不要读取或修改其他文件）" for p in images)
        cmd[2] = text
        cmd += ["--dangerously-skip-permissions", "--add-dir", str(Path(images[0]).parent)]
        cwd = str(Path(images[0]).parent)
    else:
        cmd[2] = text + "\n\n（请不要调用任何工具、不要读写任何文件，直接输出完整的 ```html 代码块。）"
        cwd = "/tmp"
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           stdin=subprocess.DEVNULL, cwd=cwd)
    except subprocess.TimeoutExpired:
        raise TimeoutError(f"timeout after {int(timeout)}s") from None
    raw = (r.stdout or "").strip()
    json_line = next((l for l in reversed(raw.splitlines()) if l.strip().startswith("{")), raw)
    if not json_line:
        raise RuntimeError((r.stderr or f"empty output, rc={r.returncode}")[:300])
    d = json.loads(json_line)
    if d.get("status") != "SUCCESS":
        raise RuntimeError(str(d.get("error") or d.get("status"))[:300])
    u = d.get("usage") or {}
    return d.get("response") or "", {
        "input_tokens": u.get("input_tokens"),
        "output_tokens": u.get("output_tokens"),
        "reasoning_tokens": u.get("thinking_tokens"),
    }, 0.0


def _cost(cfg, usage, headers) -> float:
    if headers.get("x-litellm-response-cost"):  # LiteLLM proxies report the cost per call
        return float(headers["x-litellm-response-cost"])
    p = cfg.get("price_per_mtok")  # optional {input: $, output: $}
    if p:
        return ((usage.get("input_tokens") or 0) * p["input"] + (usage.get("output_tokens") or 0) * p["output"]) / 1e6
    return 0.0


PROVIDERS = {"openai": _openai, "anthropic": _anthropic, "claude-cli": _claude_cli, "agy-cli": _agy_cli}


def chat(tag: str, text_parts, system: str, images=(), timeout: float = 1800, tries: int = 1):
    """Returns (text, usage, usd). usage has input/output/reasoning tokens and secs."""
    cfg = registry()[tag]
    fn = PROVIDERS[cfg["provider"]]
    if isinstance(text_parts, str):
        text_parts = [text_parts]
    for k in range(tries):
        t0 = time.time()
        try:
            text, usage, usd = fn(cfg, list(text_parts), list(images), system, timeout)
            usage["secs"] = round(time.time() - t0, 1)
            return text, usage, usd
        except urllib.error.HTTPError as e:
            if e.code not in RETRY or k == tries - 1:
                raise RuntimeError(f"HTTP {e.code}: {e.read()[:300]!r}") from None
        except (TimeoutError, urllib.error.URLError, subprocess.TimeoutExpired):
            if k == tries - 1:
                raise
        time.sleep(10 * (k + 1))
