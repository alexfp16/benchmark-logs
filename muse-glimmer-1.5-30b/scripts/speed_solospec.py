"""Muse Glimmer IQ3_XXS with and without the SoloSpec adapter: same prompt, seed, sampling and server settings.

Usage: python speed_solospec.py [config ...]     (results: speed_solospec.json, updated after every config)
"""
import json, os, sys, urllib.request

import speed_glimmer as S

S.EXE = r"llama-b13638-solospec\llama-server.exe"
LORA = r"solospec\Muse-Glimmer-1.5-30B-SoloSpec-F16.gguf"
OUTF = os.path.join(S.OUT, "speed_solospec.json")


def ask_var(prompt, n, seed, temp):
    body = {"messages": [{"role": "user", "content": prompt}], "max_tokens": n, "temperature": temp,
            "top_p": 0.95, "top_k": 64, "min_p": 0.0, "seed": seed, "cache_prompt": False}
    r = urllib.request.Request(S.URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=180) as resp:
        return json.load(resp)["timings"]


def cfg(ub, depth=0, mode="one-pass"):
    c = ["-c", "20480", "-ub", str(ub), "--reasoning-effort", "high"]
    if depth:
        c += ["--spec-type", "solospec", "--spec-draft-model", LORA, "--spec-draft-n-max", str(depth),
              "--spec-solospec-mode", mode]
    return c


CONFIGS = {
    "solo_off_ub256": cfg(256),
    "solo_d5_ub256": cfg(256, 5),
    "solo_d3_ub256": cfg(256, 3),
    "solo_d5_ub128": cfg(128, 5),
    "solo_d8_ub256": cfg(256, 8),
    "solo_d2_ub128": cfg(128, 2),
    "solo_d3_ub128": cfg(128, 3),
    "solo_2pass_d3_ub128": cfg(128, 3, "two-pass"),
    "solo_d3_ub128_greedy": cfg(128, 3),
    "solo_off_ub128_greedy": cfg(128),
    "solo_2pass_d5_ub256": cfg(256, 5, "two-pass"),
}


def main():
    names = sys.argv[1:] or ["solo_off_ub256", "solo_d5_ub256", "solo_d3_ub256", "solo_d5_ub128"]
    bad = S.problems()
    if bad:
        sys.exit("NOT READY: " + "; ".join(bad))
    rows = json.load(open(OUTF, encoding="utf8")) if os.path.exists(OUTF) else []
    for name in names:
        seen = []

        def ask(prompt, n):
            t = ask_var(prompt, n, len(seen), 0.0 if name.endswith("greedy") else 1.0)   # runs use seeds 1 and 2
            seen.append(t)
            return t

        S.ask = ask
        r = S.run(name, CONFIGS[name])
        r["draft"] = [[t.get("draft_n"), t.get("draft_n_accepted")] for t in seen[1:]]
        rows.append(r)
        print(json.dumps(r), flush=True)
        with open(OUTF, "w", encoding="utf8") as f:
            json.dump(rows, f, indent=2)


if __name__ == "__main__":
    main()
