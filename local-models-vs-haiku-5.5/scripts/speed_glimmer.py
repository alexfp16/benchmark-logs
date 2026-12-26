"""Speed test: Muse Glimmer 1.5 30B GSQ-RCO IQ3_XXS on llama.cpp b13595, fully on the RTX 3060.

Configs run one after another because they share the GPU. Only the server started here is ever stopped.
Usage: python speed_glimmer.py [--check] [config ...]
"""
import json, os, socket, subprocess, sys, time, urllib.request

EXE = r"llama-b13638\llama-server.exe"
MODEL = r"Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf"
OUT = os.path.dirname(os.path.abspath(__file__))
PORT = 8090
URL = f"http://127.0.0.1:{PORT}"
NEED_MIB = 10000
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
CONFIGS = {
    "c20k_f16": ["-c", "20480"],
    "c20k_f16_ub256": ["-c", "20480", "-ub", "256"],
    "c20k_f16_ub128": ["-c", "20480", "-ub", "128"],
    "c32k_f16": ["-c", "32768"],
    "c32k_q8": ["-c", "32768", "-ctk", "q8_0", "-ctv", "q8_0"],
}
HELPER = ("def helper_{i}(items, key=None):\n    out = {{}}\n    for x in items:\n        k = key(x) if key else x\n"
          "        out.setdefault(k, []).append(x)\n    return {{k: len(v) for k, v in out.items()}}\n")
PROMPT = ("Review these helper functions and write a Python `LRUCache(capacity)` class with `get`, `put`, and TTL "
          "expiry:\n\n" + "\n".join(HELPER.format(i=i) for i in range(45)))


def gpu(field):
    out = subprocess.check_output(["nvidia-smi", f"--query-gpu={field}", "--format=csv,noheader,nounits"],
                                  text=True, creationflags=NOWIN)
    return float(out.strip().splitlines()[0])


def problems():
    p = []
    if not os.path.exists(MODEL):
        p.append("model file missing")
    with socket.socket() as s:
        if s.connect_ex(("127.0.0.1", PORT)) == 0:
            p.append(f"port {PORT} is in use")
    free = gpu("memory.free")
    if free < NEED_MIB:
        p.append(f"only {free:.0f} MiB VRAM free, needs {NEED_MIB}: close Resolve and other GPU apps")
    return p


def ask(prompt, n):
    body = {"messages": [{"role": "user", "content": prompt}], "max_tokens": n, "temperature": 1.0,
            "top_p": 0.95, "top_k": 64, "min_p": 0.0, "seed": 1, "cache_prompt": False}
    r = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(),
                               {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=180) as resp:
        return json.load(resp)["timings"]


def run(name, extra):
    cmd = [EXE, "-m", MODEL, *extra, "-np", "1", "-ngl", "99", "-fit", "off", "-fa", "on", "--jinja", "-t", "6",
           "--host", "127.0.0.1", "--port", str(PORT), "--no-webui"]
    with open(os.path.join(OUT, f"speed-{name}.log"), "w", encoding="utf-8") as log:
        log.write("CMD: " + subprocess.list2cmdline(cmd) + "\n\n")
        log.flush()
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, creationflags=NOWIN)
        try:
            end = time.time() + 120
            while True:
                if proc.poll() is not None or time.time() > end:
                    return {"name": name, "error": "server did not start, see its log"}
                try:
                    urllib.request.urlopen(URL + "/health", timeout=2).read()
                    break
                except OSError:
                    time.sleep(0.5)
            ask("Say hi.", 16)
            runs = [ask(PROMPT, 400) for _ in range(2)]
            ps = r"(Get-Counter '\GPU Process Memory(pid_%d_*)\Shared Usage').CounterSamples.CookedValue" % proc.pid
            shared = subprocess.check_output(["pwsh", "-NoProfile", "-Command", ps], text=True, creationflags=NOWIN).split()
            return {"name": name, "shared_mib": [round(float(x) / 2**20) for x in shared], "free_vram_mib": gpu("memory.free"), "power_limit_w": gpu("power.limit"),
                    "prompt_n": runs[0]["prompt_n"], "gen_n": [t["predicted_n"] for t in runs],
                    "pp_tps": [round(t["prompt_per_second"], 1) for t in runs],
                    "tg_tps": [round(t["predicted_per_second"], 1) for t in runs]}
        except Exception as e:
            return {"name": name, "error": repr(e)}
        finally:
            proc.terminate()
            proc.wait(30)
            time.sleep(2)


def main():
    args = [a for a in sys.argv[1:] if a != "--check"]
    bad = problems()
    print("NOT READY: " + "; ".join(bad) if bad else "ready", flush=True)
    if bad or "--check" in sys.argv:
        sys.exit(bool(bad))
    rows = []
    for name in args or CONFIGS:
        rows.append(run(name, CONFIGS[name]))
        print(json.dumps(rows[-1]), flush=True)
        with open(os.path.join(OUT, "speed_results.json"), "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=2)


if __name__ == "__main__":
    main()
