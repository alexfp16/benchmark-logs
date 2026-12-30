"""Time a local model server: the three short prompts twice, then an optional long text file. Also shows the lowest free RAM.

    python speed_test.py                        short prompts only
    python speed_test.py my-long-file.txt       also reads the first 350,000 characters of that file

Works with any OpenAI-compatible server that streams and reports token counts. Free RAM needs psutil (pip install psutil).
"""
import argparse
import json
import pathlib
import threading
import time
import urllib.request

try:
    import psutil
except ImportError:
    psutil = None

PROMPTS = pathlib.Path(__file__).resolve().parents[1] / "prompts"


def ask(url, model, prompt, max_tokens):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens, "temperature": 0,
            "stream": True, "stream_options": {"include_usage": True}}
    req = urllib.request.Request(url + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    start, first, last, usage = time.perf_counter(), None, None, {}
    with urllib.request.urlopen(req, timeout=1800) as r:
        for line in r:
            if not line.startswith(b"data: ") or line.strip() == b"data: [DONE]":
                continue
            d = json.loads(line[6:])
            usage = d.get("usage") or usage
            for c in d.get("choices", []):
                delta = c.get("delta", {})
                if delta.get("content") or delta.get("reasoning_content"):
                    last = time.perf_counter()
                    first = first or last
    n = usage.get("completion_tokens")
    if first is None or not n:
        raise SystemExit("The server sent no text or no token count.")
    return usage.get("prompt_tokens"), n, first - start, last - first


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?", help="long text file")
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--chars", type=int, default=350_000, help="how much of the file to send")
    args = ap.parse_args()
    with urllib.request.urlopen(args.url + "/v1/models", timeout=10) as r:
        model = json.load(r)["data"][0]["id"]
    low, stop = [float("inf")], threading.Event()

    def watch():
        while not stop.wait(1):
            low[0] = min(low[0], psutil.virtual_memory().available / 2**30)

    if psutil:
        threading.Thread(target=watch, daemon=True).start()
    ask(args.url, model, "Say hello.", 64)
    jobs = [(f"{p.stem} {i}", p.read_text(encoding="utf-8").strip(), 700) for i in (1, 2) for p in sorted(PROMPTS.glob("*.txt"))]
    if args.file:
        text = pathlib.Path(args.file).read_text(encoding="utf-8", errors="replace")[:args.chars]
        jobs.append(("long", f"Read this text, then answer the question at the end.\n\n{text}\n\nQuestion: explain in detail what this text is about.", 500))
    print(model)
    tokens = seconds = 0
    for name, prompt, cap in jobs:
        read, n, wait, write = ask(args.url, model, prompt, cap)
        if name != "long":
            tokens, seconds = tokens + n - 1, seconds + write
        print(f"{name:12} {read or 0:7} tokens in   first token {wait:6.1f} s   {(n - 1) / write if write else 0:6.1f} tok/s")
    stop.set()
    print(f"short prompts, average: {tokens / seconds if seconds else 0:.1f} tok/s")
    if psutil:
        print(f"lowest free RAM: {low[0]:.1f} GiB" if low[0] < float("inf") else "lowest free RAM: the test was too short to measure")


main()
