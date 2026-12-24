"""Muse Glimmer IQ3_XXS with the DFlash drafter kept in system RAM, against no drafter. Official llama.cpp b13638.

Same prompt, sampling and seeds (1 and 2) as speed_solospec.py. Usage: python speed_dflash.py [config ...]
"""
import json, os, sys

import speed_glimmer as S
import speed_solospec as P

S.EXE = r"llama-b13638\llama-server.exe"      # speed_solospec points it at its own build
DRAFT = r"dflash\dflash-Muse-Glimmer-1.5-30B-Q4_K.gguf"
OUTF = os.path.join(S.OUT, "speed_dflash.json")
BASE = ["-c", "20480", "-ub", "256", "--reasoning-effort", "high"]


def cfg(n, *where):
    return BASE + ["--spec-type", "draft-dflash", "--spec-draft-model", DRAFT, "--spec-draft-n-max", str(n), *where]


CPU = ("--spec-draft-device", "none")               # weights and compute both on the CPU
RAM = ("--spec-draft-ngl", "0")                     # weights in RAM, the GPU may still help with compute
CONFIGS = {
    "dflash_off": BASE,
    "dflash_cpu_n3": cfg(3, *CPU),
    "dflash_cpu_n7": cfg(7, *CPU),
    "dflash_ram_n3": cfg(3, *RAM),
    "dflash_ram_n7": cfg(7, *RAM),
    "dflash_off_greedy": BASE,
    "dflash_cpu_n3_greedy": cfg(3, *CPU),
    "dflash_cpu_n7_greedy": cfg(7, *CPU),
}


def main():
    bad = S.problems()
    if bad:
        sys.exit("NOT READY: " + "; ".join(bad))
    rows = json.load(open(OUTF, encoding="utf8")) if os.path.exists(OUTF) else []
    for name in sys.argv[1:] or ["dflash_off", "dflash_cpu_n3", "dflash_ram_n3"]:
        seen = []

        def ask(prompt, n):
            t = P.ask_var(prompt, n, len(seen), 0.0 if name.endswith("greedy") else 1.0)
            seen.append(t)
            return t

        S.ask = ask
        r = S.run(name, CONFIGS[name])
        r["draft"] = [[t.get("draft_n"), t.get("draft_n_accepted")] for t in seen[1:]]
        rows.append(r)
        print(json.dumps(r), flush=True)
        json.dump(rows, open(OUTF, "w", encoding="utf8"), indent=2)


if __name__ == "__main__":
    main()
