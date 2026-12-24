# Muse Glimmer 1.5 30B on an RTX 3060 12 GB

Logs for this video: [Muse Glimmer 1.5 30B on RTX 3060 12GB: Do You Still Need 64GB RAM?](https://youtu.be/gQc8XtuKOhk)

![Task results, GPU power and VRAM during the 55-task run](telemetry/main-run.png)

Each bar at the top is one coding task. GPU power drops for a moment when one task ends and the next one starts. The
PC also lost power at 06:46, so the run was restarted at task 6 with the same settings.

## Results

**Speed**, same 2,698-token prompt, 400 tokens generated, two runs each:

| Setup | Generation |
|---|---|
| Default settings, 22 December | 21.5 tok/s |
| Default settings, next morning | 19.0 to 19.2 tok/s |
| `-ub 256`, same morning | 21.8 tok/s |
| `-ub 256`, after a restart with more VRAM free | 23.4 tok/s |
| DFlash drafter on the CPU, 3-token drafts | 16.6 to 16.9 tok/s |
| SoloSpec drafter, best setting at temperature 1.0 | 15.4 to 16.5 tok/s |
| Strata 0.2.40, no drafter | 23.0 tok/s |
| Strata 0.2.40, drafter forced on | 7.2 to 7.3 tok/s |
| Qwen 3.8 27B IQ2_XS, 32K context | 23.4 to 23.8 tok/s |

All 28 tests are in [speed/speed-results.csv](speed/speed-results.csv), with the name of the raw log for each llama.cpp test.

**Coding**, 55 private Python tasks with hidden checks:

| | Solved | Wrong | Ran out of tokens | Avg tokens | Avg time |
|---|---|---|---|---|---|
| Muse Glimmer 1.5 30B | 48 | 3 | 4 | 6,974 | 5:04 |
| NemoChonk Ultra | 50 | 5 | 0 | 8,225 | 4:56 |
| Qwen4 35B-A3B, average of 5 runs | 40.4 | 14.2 | 0.4 | 6,429 | 1:22 |

I then ran the four tasks that hit the token limit again, in three different ways:

| Retry | Solved | Avg tokens |
|---|---|---|
| Same settings, new seed | 1 of 4 | 15,091 |
| 12,288-token thinking budget | 3 of 4 | 14,163 |
| 32K token limit, no budget | 3 of 4 | 19,694 |

## Setup

- RTX 3060 12 GB, 170 W power limit, undervolted. It ran at about 1,860 MHz during the tests. Driver 621.14.
- Ryzen 5 5600, 64 GB DDR4-2666, Windows 11
- llama.cpp b13638, official Windows CUDA build. The 22 December test used b13595.
- Model: `Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf` from
  [ISTA-DASLab](https://huggingface.co/ISTA-DASLab/Muse-Glimmer-1.5-30B-GSQ-RCO-GGUF), SHA-256
  `744d7b43e7b256047920671588dc3e6ad6fb23b99f5cc68e512cfc856c620762`
- Sampling: temperature 1.0, top_p 0.95, top_k 64, min_p 0
- Coding runs: high reasoning effort, 16,384-token limit, seed 1

Server command for the main coding run:

```
llama-server -m Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf -c 20480 -ub 256 -np 1 -ngl 99 -fit off -fa on --jinja --reasoning-effort high -t 6
```

## Run the speed test yourself

You need Windows, an Nvidia card with about 10 GB of VRAM free, Python and PowerShell 7.

1. Set `EXE` and `MODEL` at the top of `scripts/speed_glimmer.py` to your own paths.
2. Close your browser and anything else that uses the GPU.
3. Run it:

```
python scripts/speed_glimmer.py c20k_f16_ub256
```

It takes about a minute and prints the speed, free VRAM and shared memory. On another OS or engine, send
`prompts/speed-test.txt` to your server with the sampling above and generate 400 tokens.

If yours is slower, check the shared memory first. Mine lost over 10% when about 64 MB more of it ended up in system RAM.

## How the files fit together

- `codebench/main-run.csv` has the start and finish time of every task. Those times line up with
  `telemetry/telemetry-2026-12-23.csv`: the GPU was at 90% load or higher for 99.8% of the time a task was running.
- Token counts in the CSV files match the requests in `codebench/logs/main-run-server.log`, in the same order. The log
  also has two unfinished requests. One is from when I paused for the drafter tests, the other is the power cut.
- `codebench/other-models.csv` has the per-task results for NemoChonk Ultra and Qwen4, with the same task numbers.
- Times are local time on the PC. Task times come from the log, which counts from the server start, so they can be
  about a second off.

## What these logs don't cover

- One full run for Glimmer and one for NemoChonk Ultra. A gap of a task or two can be luck.
- The speed tests use one prompt.
- The llama.cpp speed tests from `speed_glimmer.py`, `speed_builds.py` and `speed_36k.py` left the reasoning effort at the model's
  default. The coding runs and the other speed tests used high.
- The test called `strata-iq3xxs-dflash2-forced` never loaded the drafter, so it is a second no-drafter run. The one that
  did load it is `strata-iq3xxs-dflash2-direct`.
- There are no raw timing logs for Strata without the drafter, only the saved results.
- I have no logs for the 6 to 7 tok/s I remembered from Qwen 3.8 IQ3_XXS, or for the VRAM I got back by closing
  Firefox and turning off monitors.
- SoloSpec needed a llama.cpp build with an unmerged pull request,
  [ggml-org/llama.cpp#35316](https://github.com/ggml-org/llama.cpp/pull/35316), at commit 5518c75.
