"""Does the 36K context for the 32K-cap round fit in VRAM at full speed? Compares it with the 20K context used so far."""
import json, os, sys

import speed_glimmer as S

CONFIGS = {
    "r3_c20k_ub256": ["-c", "20480", "-ub", "256"],
    "r3_c36k_ub256": ["-c", "36864", "-ub", "256"],
    "r3_c36k_ub128": ["-c", "36864", "-ub", "128"],
}
bad = S.problems()
if bad:
    sys.exit("NOT READY: " + "; ".join(bad))
rows = []
for name, extra in CONFIGS.items():
    rows.append(S.run(name, extra))
    print(json.dumps(rows[-1]), flush=True)
    json.dump(rows, open(os.path.join(S.OUT, "speed_36k.json"), "w", encoding="utf-8"), indent=2)
