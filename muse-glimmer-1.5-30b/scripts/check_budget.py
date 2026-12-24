"""Does llama.cpp's --reasoning-budget really end Muse Glimmer's thinking? Small budget (200), one harmless prompt.

Passes when the thinking stops near the budget, the message is in it, and a normal answer with code follows."""
import json, os, subprocess, sys, time, urllib.request

import speed_glimmer as S

BUDGET = 200
MSG = "\n\nI have reached my thinking budget. I will now write the complete Python solution.\n"
PROMPT = ("Write a Python function `merge_intervals(intervals)` that merges overlapping and touching intervals, "
          "handles unsorted input and rejects reversed pairs. Think about the edge cases carefully first.")


def post(path, body):
    r = urllib.request.Request(S.URL + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=150) as resp:
        return json.load(resp)


bad = S.problems()
if bad:
    sys.exit("NOT READY: " + "; ".join(bad))
cmd = [S.EXE, "-m", S.MODEL, "-c", "20480", "-ub", "256", "-np", "1", "-ngl", "99", "-fit", "off", "-fa", "on", "--jinja",
       "--reasoning-effort", "high", "-t", "6", "--reasoning-budget", str(BUDGET), "--reasoning-budget-message", MSG,
       "--host", "127.0.0.1", "--port", str(S.PORT), "--no-webui"]
with open(os.path.join(S.OUT, "check_budget-server.log"), "w", encoding="utf-8") as log:
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, creationflags=S.NOWIN)
    try:
        end = time.time() + 120
        while True:
            if proc.poll() is not None or time.time() > end:
                sys.exit("server did not start")
            try:
                urllib.request.urlopen(S.URL + "/health", timeout=2).read()
                break
            except OSError:
                time.sleep(0.5)
        r = post("/v1/chat/completions", {"messages": [{"role": "user", "content": PROMPT}], "max_tokens": 1500,
                                          "temperature": 1.0, "top_p": 0.95, "top_k": 64, "min_p": 0.0, "seed": 1,
                                          "reasoning_effort": "high"})
        m = r["choices"][0]["message"]
        think, text = m.get("reasoning_content") or "", m.get("content") or ""
        n = len(post("/tokenize", {"content": think})["tokens"])
        out = {"budget": BUDGET, "thinking_tokens": n, "message_found": MSG.strip() in think, "answer_has_code": "def " in text,
               "finish": r["choices"][0]["finish_reason"], "total_tokens": r["usage"]["completion_tokens"],
               "thinking_end": think[-260:], "answer_start": text[:300]}
        print(json.dumps(out, indent=2))
        json.dump(out, open(os.path.join(S.OUT, "check_budget.json"), "w", encoding="utf-8"), indent=2)
    finally:
        proc.terminate()
        proc.wait(30)
