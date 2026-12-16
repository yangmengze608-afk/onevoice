"""OpenAI-compatible client for the shared local llama-server (Spark-X2.6-4B Q4_K_M).
Streams every request so we can measure time-to-first-token (TTFT) and full-generation latency.
Written by us for OneVoice; not part of SkillHub or ios-accessibility."""
import json
import os
import subprocess
import time
import urllib.request

BASE = os.environ.get("SPARK_BASE_URL", "http://127.0.0.1:8090/v1")
MODEL_ALIAS = "spark-x2.6-4b-q4km"
GGUF_REPO = "XHToken/Spark-X2.6-4B-GGUF"
GGUF_REVISION = "0f8445c84c2ce40aa97c6b1d4f12cc1390dc1a42"
GGUF_FILE = "Spark-X2.6-4B-Q4_K_M.gguf"
GGUF_SHA256 = "91cb2811aebb47ac916aa619d27d4cdd7f4143106b7917accb8ead4cd7f5cbd9"
RUNTIME = "llama.cpp b12556 (commit 50518b64c), macos-arm64 Metal release build"


class SparkAPI:
    def __init__(self, base: str = BASE):
        self.base = base.rstrip("/")
        self.device = "llama.cpp Metal (-ngl 99)"
        props = json.load(urllib.request.urlopen(self.base.replace("/v1", "") + "/props", timeout=10))
        self.versions = {"runtime": RUNTIME, "server_build": props.get("build_info"),
                         "model_path": props.get("model_path"), "n_ctx": props.get("default_generation_settings", {}).get("n_ctx"),
                         "gguf_revision": GGUF_REVISION, "gguf_sha256": GGUF_SHA256}
        self.load_s = None  # measured separately at server start (see docs/SPARK_LOCAL_SERVICE.md)

    def generate(self, messages, max_new_tokens: int = 200, stop_after_lines: int | None = None) -> dict:
        body = {"model": MODEL_ALIAS, "messages": messages, "stream": True, "temperature": 0, "top_k": 1,
                "seed": 724, "max_tokens": max_new_tokens,
                "chat_template_kwargs": {"enable_thinking": False},
                "stream_options": {"include_usage": True}}
        req = urllib.request.Request(self.base + "/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        t0 = time.perf_counter()
        ttft = None
        parts, reasoning, usage, timings, finish = [], [], {}, {}, None
        early = False
        with urllib.request.urlopen(req, timeout=120) as resp:
            for line in resp:
                line = line.decode("utf-8").strip()
                if not line.startswith("data:"):
                    continue
                payload = line[5:].strip()
                if payload == "[DONE]":
                    break
                ev = json.loads(payload)
                if ev.get("usage"):
                    usage = ev["usage"]
                if ev.get("timings"):
                    timings = ev["timings"]
                for ch in ev.get("choices", []):
                    d = ch.get("delta", {})
                    txt = d.get("content") or ""
                    rtxt = d.get("reasoning_content") or ""
                    if (txt or rtxt) and ttft is None:
                        ttft = time.perf_counter() - t0
                    parts.append(txt)
                    reasoning.append(rtxt)
                    if ch.get("finish_reason"):
                        finish = ch["finish_reason"]
                if stop_after_lines and not early:
                    done_lines = [l for l in "".join(parts).split("\n")[:-1] if l.strip()]
                    if len(done_lines) >= stop_after_lines:
                        early = True
                        break
        lat = time.perf_counter() - t0
        out_tok = usage.get("completion_tokens")
        if early:
            finish, out_tok = "early_stop", None
        return {"raw": "".join(parts), "reasoning": "".join(reasoning), "finish_reason": finish, "early_stop": early,
                "n_stream_chunks": len(parts),
                "input_tokens": usage.get("prompt_tokens"), "output_tokens": out_tok if out_tok is not None else len([p for p in parts if p]),
                "ttft_s": round(ttft, 4) if ttft is not None else None, "latency_s": round(lat, 4),
                "server_timings": timings}


def server_rss_mb(port: int = 8090) -> float | None:
    """Resident memory of the llama-server process listening on the port (macOS lsof + ps)."""
    try:
        pid = subprocess.check_output(["lsof", "-t", f"-iTCP:{port}", "-sTCP:LISTEN"], text=True).split()[0]
        rss_kb = int(subprocess.check_output(["ps", "-o", "rss=", "-p", pid], text=True).strip())
        return round(rss_kb / 1024, 1)
    except Exception:
        return None
