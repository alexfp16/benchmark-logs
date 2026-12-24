"""Speed of a running OpenAI-style server (Strata or llama.cpp) on Muse Glimmer: decode tok/s from stream timestamps.

"write" is the prompt every llama.cpp speed test used (LRUCache, seeds 1 and 2, 400 tokens). "edit" asks for small changes
to code that is already in the prompt, which is where pattern-guessing helps. Temperature 1.0, high effort.
Usage: python speed_strata.py LABEL [URL]     (results are added to speed_strata.json)
"""
import json, os, subprocess, sys, time, urllib.request

import speed_glimmer as S

LABEL = sys.argv[1]
URL = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8080"
OUTF = os.path.join(S.OUT, "speed_strata.json")
EDIT = ("Add type hints to every function below and rename `out` to `counts`. Reply with the full code only.\n\n"
        + "\n".join(S.HELPER.format(i=i) for i in range(8)))


def ask(prompt, n, seed):
    body = {"messages": [{"role": "user", "content": prompt}], "max_tokens": n, "temperature": 1.0, "top_p": 0.95, "top_k": 64,
            "min_p": 0.0, "seed": seed, "reasoning_effort": "high", "stream": True, "stream_options": {"include_usage": True}}
    r = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    t0, first, last, usage, extra = time.time(), None, None, None, {}
    with urllib.request.urlopen(r, timeout=180) as resp:
        for line in resp:
            if not line.startswith(b"data: ") or line.strip() == b"data: [DONE]":
                continue
            d = json.loads(line[6:])
            usage = d.get("usage") or usage
            if d.get("timings"):
                extra = d["timings"]
            delta = (d.get("choices") or [{}])[0].get("delta") or {}
            if any(delta.get(k) for k in ("content", "reasoning_content", "reasoning")):
                last = time.time()
                first = first or last
    gen = usage["completion_tokens"]
    return {"gen": gen, "prompt": usage["prompt_tokens"], "ttft_s": round(first - t0, 2), "tps": round((gen - 1) / (last - first), 1),
            "server_tps": round(extra["predicted_per_second"], 1) if extra.get("predicted_per_second") else None}


ask("Say hi.", 16, 1)
row = {"label": LABEL, "time": time.strftime("%Y-%m-%d %H:%M"), "power_limit_w": S.gpu("power.limit")}
row["write"] = [ask(S.PROMPT, 400, s) for s in (1, 2)]
row["free_vram_mib"] = S.gpu("memory.free")
row["edit"] = [ask(EDIT, 900, 1)]
ps = r"(Get-Counter '\GPU Process Memory(*)\Shared Usage' -ErrorAction SilentlyContinue).CounterSamples | ? InstanceName -match ((Get-Process strata-glimmer,llama-server -ErrorAction SilentlyContinue | % { 'pid_' + $_.Id + '_' }) -join '|') | % { [math]::Round($_.CookedValue/1MB) }"
row["shared_mib"] = subprocess.run(["pwsh", "-NoProfile", "-Command", ps], capture_output=True, text=True, creationflags=S.NOWIN).stdout.split()
rows = json.load(open(OUTF, encoding="utf-8")) if os.path.exists(OUTF) else []
rows.append(row)
json.dump(rows, open(OUTF, "w", encoding="utf-8"), indent=2)
print(json.dumps(row, indent=1))
