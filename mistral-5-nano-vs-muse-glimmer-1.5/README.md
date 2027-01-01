# Mistral 5 Nano vs Muse Glimmer 1.5 on an RTX 3060 12 GB

Logs for this video: [Mistral 5 Nano vs Muse Glimmer 1.5: Which Local LLM for 2027?](https://youtu.be/q2oFAP4P1jU)

The two models tie on my smaller coding tests, so I gave them whole programs to write. That's where they split.

![Checks passed on three whole programs, first try and after one retry](whole-programs/checks-passed.png)

Mistral 5 Nano is also called NemoChonk 95B, and that's the name you'll see in the logs. I ran two versions of it: Strata's Ultra, and
ISTA's smaller IQ2_S.

## Results

**Whole programs.** Three private programs, two runs each, so six answers per model. Each prompt is about 1,600 to 2,000 words of
rules, and a program only passes if it gets all of its 26 to 32 checks right:

| | Passed, first try | Checks, first try | Average per program | Time per program | Passed after one retry | Checks after the retry | Time per retry |
|---|---|---|---|---|---|---|---|
| Glimmer IQ3_XXS | 1 of 6 | 149 of 174 | 85% | 24.0 min | 5 of 6 | 168 of 174 | 24.6 min |
| Nano IQ2_S | 2 of 6 | 92 of 174 | 52% | 12.6 min | 3 of 6 | 134 of 174 | 12.0 min |
| Nano Ultra | 1 of 6 | 75 of 174 | 42% | 18.4 min | 3 of 6 | 109 of 174 | 16.0 min |

The average counts every program the same, and that's the percentage in the video. Only the failed programs got a retry. The model got
its own code back with a short note about what failed.

**Checks passed per program**, first try → after the retry:

| | A, run 1 (of 26) | A, run 2 (of 26) | B, run 1 (of 32) | B, run 2 (of 32) | C, run 1 (of 29) | C, run 2 (of 29) |
|---|---|---|---|---|---|---|
| Glimmer IQ3_XXS | 23 → 26 | 20 → 26 | 32 | 28 → 32 | 23 → 23 | 23 → 29 |
| Nano IQ2_S | 4 → 26 | 3 → 18 | 24 → 27 | 3 → 5 | 29 | 29 |
| Nano Ultra | 0 → 3 | 4 → 4 | 29 → 32 | 5 → 32 | 29 | 8 → 9 |

One early mistake can fail a lot of checks. 3 of 32 doesn't mean 29 bugs.

**Rules broken in the first tries.** The three prompts have 156 rules, so that's 312 per model over two runs:

| | Broken | Skipped | Misread | Understood, but coded wrong | My prompt was unclear |
|---|---|---|---|---|---|
| Glimmer IQ3_XXS | 5 of 312 | 1 | 0 | 4 | 0 |
| Nano IQ2_S | 12 of 312 | 4 | 4 | 3 | 1 |
| Nano Ultra | 12 of 312 | 4 | 3 | 5 | 0 |

**Writing code**, Codebench, 55 private Python tasks, with a 16,384-token answer limit:

| | Solved | Average time per task | Ran out of tokens |
|---|---|---|---|
| Nano Ultra | 50 | 4:56 | 0 |
| Nano IQ2_S | 49 | 2:40 | 0 |
| Glimmer IQ3_XXS | 48 | 5:04 | 4 |
| Glimmer IQ3_XXS, its 4 run-outs again with a 12,288-token thinking limit | 51 | | 0 |
| Qwen4 IQ3_XXS, average of 4 runs | 38.8 | | |

**Fixing code**, Plantbench, first 20 tasks with 3 planted bugs each:

| | Token limit | Tasks solved | Bugs fixed | Edit couldn't be applied | Time |
|---|---|---|---|---|---|
| Nano Ultra | 16,384 | 17 of 20 | 56 of 60 | 1 | 91 min |
| Nano IQ2_S | 16,384 | 14 of 20 | 47 of 60 | 3 | 65 min |
| Glimmer IQ3_XXS | 16,384 | 17 of 20 | 55 of 60 | 1 | 115 min |
| Nano IQ2_S | 32,768 | 19 of 20 | 59 of 60 | 0 | 73 min |
| Qwen4 IQ3_XXS | 16,384 | 11 of 20 | 38 of 60 | 2 | 30 min |

I only ran the 32,768 limit on Nano IQ2_S, so don't compare its 19 with the others' 17.

**Fixing code, hard 8**, with one vague bug report for all three bugs:

| | Tasks solved | Bugs fixed | Time |
|---|---|---|---|
| Nano Ultra | 2 of 8 | 15 of 24 | 56 min |
| Nano IQ2_S | 2 of 8 | 13 of 24 | 35 min |
| Glimmer IQ3_XXS | 3 of 8 | 12 of 24 | 73 min |

**Nano's writing speed.** Two short and two long prompts each, 32K window:

| | Engine | Writing speed |
|---|---|---|
| Nano IQ2_S | Strata 0.2.44 | 45.6 to 48.9 tok/s |
| Nano IQ2_S | llama.cpp b13638 | 17.7 to 18.1 tok/s |
| Nano Ultra | Strata 0.2.44 | 31.3 to 32.2 tok/s |

## Setup

- RTX 3060 12 GB, 170 W power limit, undervolted
- Ryzen 5 5600, 64 GB DDR4-2666, Windows 11
- High reasoning effort, no draft model for Nano or Glimmer, and each model's own sampling settings
- Whole programs: 40,960 tokens per answer, and thinking stopped at 30,720. Glimmer ran on llama.cpp b13638 with a 56K window, and Nano
  on Strata 0.2.45 with a 96K window.
- The Codebench and Plantbench runs are from 7 to 30 December, on a few different Strata versions. Qwen4's bug-fixing run was made with
  Windows capped at 32 GB of RAM.

| Model | File |
|---|---|
| Glimmer IQ3_XXS | [ISTA-DASLab GSQ-RCO](https://huggingface.co/ISTA-DASLab/Muse-Glimmer-1.5-30B-GSQ-RCO-GGUF) |
| Nano IQ2_S | [ISTA-DASLab GSQ-RCO](https://huggingface.co/ISTA-DASLab/NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-GGUF) |
| Nano Ultra | Strata Ultra pack |
| Qwen4 IQ3_XXS | [ISTA-DASLab GSQ-RCO](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF) |

Glimmer for normal use:

```
llama-server -m Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf -c 20480 -ub 256 -np 1 -ngl 99 -fit off -fa on --jinja --reasoning-effort high -t 6 --reasoning-budget 12288
```

For the whole programs I used `-c 57344 -ub 128 --reasoning-budget 30720` instead.

Nano IQ2_S:

```
strata launch --family nemochonk --model gsq-rco-iq2_s --model-path "path\to\NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-IQ2_S.gguf" --context 256k --vision off --mtp off --tune skip
```

## How the files fit together

- `whole-programs/results.csv` has one row per try: checks passed, tokens, time, lines of code and whether thinking was cut off.
- `whole-programs/rule-check.csv` is the rules table above.
- `whole-programs/logs/` has the server and engine logs from those runs.
- `codebench/results.csv`, `plantbench/first-20.csv` and `plantbench/hard-8.csv` have the result, tokens and time per task. The task
  numbers are the same as in the older folders.
- `speed/results.csv` has every prompt from Nano's speed test.
- `telemetry/` has GPU and CPU readings from the whole-program runs on 30 and 31 December.
- `scripts/chart.py` draws the picture at the top.

Some numbers in the video come from older tests, and their logs are already here:

- Glimmer's speed and the `-ub 256` setting: [Glimmer folder](../muse-glimmer-1.5-30b/)
- Nano's long chat with a 256K window: [256K folder](../mistral-5-nano-vs-qwen4-256k/)
- Reading long prompts, and 32 GB of RAM: [32 GB folder](../32gb-ram-which-model/)

## What these logs don't cover

- The prompts, the checks and the answers. They're private, so new models can't train on them.
- A fair start for the comparison. I set the rules for picking a winner after I'd seen Glimmer's and Ultra's programs, and before the
  Nano IQ2_S run. I'd also seen earlier answers from IQ2_S on two of the three programs.
- A fourth program. Glimmer and Ultra ran out of tokens on it, so I left it out of the test. It's still in their
  server logs, and so is one Ultra answer that got cut off when its server stopped on 30 December.
- The first version of the checks. One check tested something the prompt never said, so I removed it and scored every answer again. All
  numbers here use the final checks. But the notes Glimmer and Ultra got for their retries came from the older checks. Glimmer also got
  a retry for program B, run 1, which passes the final checks, so that retry is in the log and not in the table.
- Glimmer's server log for the night's first tries and its first retry. llama.cpp starts the log file over each time the server starts,
  so only the last part is left. The results table has all of them.
- How I sorted the broken rules. Skipped, misread or coded wrong was my judgement call.
- More than two runs per program, and more than one run of the 55, 20 and 8 tasks, except Qwen4's 55. A difference of one or two can be
  luck.
- Which model is better at the same number of bits. These are the versions that run on my PC.
- Glimmer in a long chat. I haven't tested it.
