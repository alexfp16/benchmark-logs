"""Compare llama.cpp builds on Muse Glimmer with the Codebench server settings (20K context).

Runs in A B B A order so warm-up and drift hit both builds equally. Reuses run() from speed_glimmer.py.
Usage: python speed_builds.py b13595 b13638
"""
import json, os, statistics, sys

a, b = sys.argv[1:3]
sys.argv = [sys.argv[0], "--import"]
import speed_glimmer as S

bad = S.problems()
if bad:
    sys.exit("NOT READY: " + "; ".join(bad))
rows = []
for i, build in enumerate((a, b, b, a), 1):
    S.EXE = rf"llama-{build}\llama-server.exe"
    r = {"build": build, **S.run(f"{build}-r{i}", S.CONFIGS["c20k_f16"])}
    rows.append(r)
    print(json.dumps(r), flush=True)
    with open(os.path.join(S.OUT, f"speed_{a}_vs_{b}.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)
for key in ("tg_tps", "pp_tps"):
    m = {x: statistics.mean(v for r in rows if r["build"] == x for v in r.get(key, [])) for x in (a, b)}
    print(f"{key}: {a} {m[a]:.2f} | {b} {m[b]:.2f} | {100 * (m[b] / m[a] - 1):+.1f}%")
