# Local models on an RTX 3060 12 GB vs Claude Haiku 5.5

Logs for this video: [New Local LLMs vs Claude Haiku 5.5: How Big Is the Gap on 12GB?](https://youtu.be/NXsVC9q6KCo)

![Bugs fixed per task, GPU power and VRAM during the hard 8 runs](telemetry/hard-8.png)

Each block at the top is one of the eight hard tasks, with the number of bugs the model fixed. Glimmer runs fully on the card,
so it draws the most power. NemoChonk Ultra and Qwen4 keep part of the model in system RAM.

## Results

**Writing code**, Codebench, 55 private Python tasks with hidden checks:

| | Solved | Runs |
|---|---|---|
| Claude Haiku 5.5, medium effort, cloud, no token limit | 52 | 1 |
| Claude Haiku 5.5, low effort, cloud, no token limit | 51 | 1 |
| NemoChonk Ultra | 50 | 1 |
| Muse Glimmer 1.5 30B | 48 | 1 |
| Muse Glimmer 1.5 30B, with its 4 run-outs retried under a thinking limit | 51 | 1 + retry |
| Qwen4 35B-A3B | 40.4 | average of 5 |
| Dory2.0 4B, 2 loops | 20 | 1 |

**Fixing code**, Plantbench, first 20 tasks. Each task is real open-source code with 3 planted bugs. It only counts as solved if all
three are fixed and nothing else broke:

| | Tasks solved | Bugs fixed | Total time |
|---|---|---|---|
| Claude Haiku 5.5, medium effort | 19 of 20 | 59 of 60 | not measured |
| Claude Haiku 5.5, low effort | 19 of 20 | 58 of 60 | not measured |
| NemoChonk Ultra | 17 of 20 | 56 of 60 | 91 min |
| Muse Glimmer 1.5 30B | 17 of 20 | 55 of 60 | 115 min |
| Qwen4 35B-A3B | 8 of 20 | 36 of 60 | 47 min |
| Dory2.0 4B, 2 loops | 0 of 20 | 7 of 60 | 99 min |

**Fixing code, hard 8.** The bug report is one vague complaint for all three bugs:

| | Tasks solved | Bugs fixed | Broke existing tests | Total time |
|---|---|---|---|---|
| Muse Glimmer 1.5 30B | 3 of 8 | 12 of 24 | 3 of 8 | 73 min |
| NemoChonk Ultra | 2 of 8 | 15 of 24 | 5 of 8 | 56 min |
| Qwen4 35B-A3B | 0 of 8 | 6 of 24 | 7 of 8 | 21 min |

I used Haiku to check if these eight were hard enough. With one clear report per bug it failed 1 of 8. With the vague report it
failed 5 of 8. I made this set harder until Haiku failed, so please don't rank it against the local models here.

NemoChonk Ultra hit its thinking limit on 7 of the 8. I ran those 7 again with a 32,768-token limit. It solved 3 instead of 1 and
took 93 minutes instead of 49. The score above stays the 16,384 one.

**Speed of the smaller Muse Glimmer file**, Strata 0.2.41, 400 tokens generated:

| File | Drafter | Writing, two runs | One code-edit prompt |
|---|---|---|---|
| IQ3_XXS | off | 23.7 and 23.8 tok/s | 23.8 tok/s |
| IQ2_XS | off | 25.8 and 25.5 tok/s | 25.8 tok/s |
| IQ2_XS | on | 28.0 and 29.1 tok/s | 37.0 tok/s |

## Setup

- RTX 3060 12 GB, 170 W power limit, undervolted
- Ryzen 5 5600, 64 GB DDR4-2666, Windows 11
- Every model got one answer per task. No model could run its code or try again.
- Local models: high reasoning effort, 16,384-token limit with the thinking included, seed 1, temperature 1.0
- Thinking stopped at about 12,288 tokens in all the fixing tests. Strata does that by default. On llama.cpp I set it with
  `--reasoning-budget 12288`.
- Haiku ran through Claude Code, with a fresh agent for every task and no token limit. It went over 16,384 tokens on 2 of the 55
  writing tasks and 2 of the 20 fixing tasks at medium effort.

| Model | File | Writing | Fixing |
|---|---|---|---|
| NemoChonk Ultra | Strata Ultra pack | Strata 0.2.36 | Strata 0.2.41 |
| Muse Glimmer 1.5 30B | ISTA-DASLab GSQ-RCO IQ3_XXS | llama.cpp b13638 | llama.cpp b13638 |
| Qwen4 35B-A3B | Unsloth UD-Q4_K_XL | Strata, 0.2.27 to 0.2.29 and a test build | Strata 0.2.40, hard 8 on 0.2.41 |
| Dory2.0 4B | q4tp for writing, DMix-Q4_K_M for fixing | cortiq 0.9.68 | llama.cpp fork, commit c7a2009 |

Server command for Muse Glimmer in the fixing tests:

```
llama-server -m Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf -c 30720 -ub 256 -np 1 -ngl 99 -fit off -fa on --jinja --reasoning-effort high -t 6 --reasoning-budget 12288 --reasoning-budget-message "I have reached my thinking budget. I will now write the final answer."
```

The budget message had line breaks around it in my runs. Here it's on one line.

NemoChonk Ultra:

```
strata launch --family nemochonk --model ultra --context 32k --vision off --mtp off --tune skip
```

Qwen4:

```
strata launch --family qwen4-35b-a3b --model ud-q4_k_xl --context 64k --effort high --tune skip
```

## Run the speed test yourself

You need Strata, Python and an Nvidia card with about 10 GB of VRAM free.

1. Close your browser and anything else that uses the GPU.
2. Start the model with the drafter on:

```
strata launch --family glimmer --model gsq-rco-iq2_xs --context 32k --parallel 1 --vision off --effort high --mtp on
```

3. In a second terminal, run the test. The name at the end is just a label for your result:

```
python scripts/speed_strata.py my-card
```

It works with any OpenAI-style server. Put the address after the label if yours isn't on port 8080. The two prompts are also in
`prompts/` as plain text.

## How the files fit together

- `codebench/results.csv` has every writing task for every run. The task numbers are the same as in the
  [Muse Glimmer folder](../muse-glimmer-1.5-30b/), which also has the server logs for Glimmer's writing run.
- `plantbench/first-20.csv` and `plantbench/hard-8.csv` have the result, bugs fixed, tokens and time per task, and whether the
  thinking was cut off. An answer problem means the edit was missing or didn't fit the file, so all three fixes were lost.
- `plantbench/first-20-by-kind-of-bug.csv` splits the 60 bugs into four kinds.
- The start and finish times in `hard-8.csv` are added up from the time each task took. Grading between tasks isn't included, so
  they can be up to half a minute early near the end of a run.
- `telemetry/` covers the local fixing runs and the speed tests, except Dory's.
- `scripts/chart.py` draws the picture at the top from these files.

## What these logs don't cover

- The coding tasks, bug reports and answers. Both benchmarks are private, so new models can't train on them.
- One run per model on Plantbench. A gap of a task or two can be luck.
- Haiku's own logs, because they contain the tasks. I also didn't save its times, or its token counts for the hard 8.
- Server logs for the writing runs of NemoChonk Ultra, Qwen4 and Dory. Those are results only.
- For IQ2_XS without the drafter, turning it off in `strata launch` didn't work, so I started Strata with my own config file.
- The server log for Glimmer's first 20 tasks. The hard 8 run overwrote it, so only the results and telemetry are left.
- Token counts in Haiku's rows come from Claude Code's logs. The local ones come from the model servers.
- Glimmer and Qwen4 were stopped and restarted during the first 20 tasks, with the same settings. Finished tasks were kept.
- Dory's two scores come from different engines and files, so don't compare them with each other.
- Everyone gets one answer here. A coding agent that can test its own fix may do better.
- The original open-source files are public, so any of these models may have seen the correct version in training.
- I didn't measure the quality of IQ2_XS. The 43 tok/s in the video is Strata's own number.
