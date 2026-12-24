"""Qwen 3.8 27B against Muse Glimmer at 32K context on the RTX 3060: same prompt, 400 tokens, seeds 1 and 2.

"auto" = llama.cpp's defaults (it decides how many layers fit). "all" = every layer forced onto the GPU.
Usage: python speed_qwen38.py [config ...]     (results: speed_qwen38.json)
"""
import json, os, re, subprocess, sys, time, urllib.request

import speed_glimmer as S
import speed_solospec as P

S.EXE = r"llama-b13638\llama-server.exe"
QWEN = r"gsq-rco_Qwen3.8-27B\Qwen3.8-27B-GSQ-RCO-IQ2_XS-mtp.gguf"
ALL = ["-ngl", "99", "-fit", "off"]
CONFIGS = {
    "qwen38_iq2xs_32k_auto": (QWEN, ["-c", "32768"]),
    "qwen38_iq2xs_32k_all": (QWEN, ["-c", "32768", "-ub", "256", *ALL]),
    "glimmer_iq3xxs_32k_all": (S.MODEL, ["-c", "32768", "-ub", "256", "--reasoning-effort", "high", *ALL]),
}
OUTF = os.path.join(S.OUT, "speed_qwen38.json")


def run(name, model, extra):
    cmd = [S.EXE, "-m", model, *extra, "-np", "1", "-fa", "on", "--jinja", "-t", "6", "--host", "127.0.0.1", "--port", str(S.PORT), "--no-webui", "-lv", "4"]
    lp = os.path.join(S.OUT, f"speed-{name}.log")
    with open(lp, "w", encoding="utf-8") as log:
        log.write("CMD: " + subprocess.list2cmdline(cmd) + "\n\n")
        log.flush()
        before = S.gpu("memory.free")
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, creationflags=S.NOWIN)
        try:
            end = time.time() + 180
            while True:
                if proc.poll() is not None or time.time() > end:
                    return {"name": name, "error": "server did not start, see its log"}
                try:
                    urllib.request.urlopen(S.URL + "/health", timeout=2).read()
                    break
                except OSError:
                    time.sleep(0.5)
            P.ask_var("Say hi.", 16, 0, 1.0)
            runs = [P.ask_var(S.PROMPT, 400, seed, 1.0) for seed in (1, 2)]
            ps = r"(Get-Counter '\GPU Process Memory(pid_%d_*)\Shared Usage').CounterSamples.CookedValue" % proc.pid
            shared = subprocess.check_output(["pwsh", "-NoProfile", "-Command", ps], text=True, creationflags=S.NOWIN).split()
            r = {"name": name, "tg_tps": [round(t["predicted_per_second"], 1) for t in runs], "pp_tps": [round(t["prompt_per_second"]) for t in runs],
                 "gen_n": [t["predicted_n"] for t in runs], "shared_mib": [round(float(x) / 2**20) for x in shared], "free_before_mib": before, "free_loaded_mib": S.gpu("memory.free")}
        except Exception as e:
            return {"name": name, "error": repr(e)}
        finally:
            proc.terminate()
            proc.wait(30)
            time.sleep(2)
    txt = open(lp, encoding="utf-8", errors="replace").read()
    r["layers"] = sorted(set(re.findall(r"offloaded (\d+/\d+) layers", txt)))
    r["buffers"] = sorted(set(re.findall(r"(\S+ (?:model|KV|RS|compute) buffer size\s*=\s*[\d.]+ MiB)", txt)))
    return r


bad = S.problems()
if bad:
    sys.exit("NOT READY: " + "; ".join(bad))
rows = json.load(open(OUTF, encoding="utf-8")) if os.path.exists(OUTF) else []
for name in sys.argv[1:] or CONFIGS:
    rows.append(run(name, *CONFIGS[name]))
    print(json.dumps(rows[-1]), flush=True)
    json.dump(rows, open(OUTF, "w", encoding="utf-8"), indent=2)
