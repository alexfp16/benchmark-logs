# 32 GB of RAM and an RTX 3060 12 GB: which local model should you run?

Logs for this video: [Best Local LLM for 32GB RAM: Qwen4, Mistral 5 Nano or Glimmer?](https://youtu.be/WINktklbZp8)

It compares four local models with 64 GB of RAM and with Windows capped at 32 GB.

![Writing speed of all four models with 64 GB and 32 GB](speed/speed-64-vs-32.png)

My PC has 64 GB. For the 32 GB tests I capped Windows with one command and left the sticks in. Mistral 5 Nano is also called
NemoChonk 95B, and that's the name you'll see in the logs.

## Results

**Short answers.** Three prompts, asked twice, up to 700 tokens each. One number per run:

| | 64 GB | 32 GB |
|---|---|---|
| Qwen4 IQ3_XXS | 132.5, 135.5 tok/s | 116.6, 134.5 tok/s |
| Qwen4 UD-Q4_K_XL | 102.9, 98.1 tok/s | 58.5, 61.0 tok/s |
| Nano IQ2_S | 48.5, 47.8 tok/s | 29.2, 30.7 tok/s |
| Glimmer IQ3_XXS | 24.2 tok/s | 24.4 tok/s |

**The longest prompt each model got.** One number per run:

| | Prompt tokens | First token, 64 GB | First token, 32 GB | Writing after it, 64 GB | Writing after it, 32 GB |
|---|---|---|---|---|---|
| Qwen4 IQ3_XXS | 111,425 | 50.82, 50.96 s | 55.8, 56.21 s | 112.5, 116.7 tok/s | 105.6, 115.9 tok/s |
| Qwen4 UD-Q4_K_XL | 111,425 | 56.71, 52.24 s | 58.69, 58.73 s | 91.5, 91.5 tok/s | 56.3, 57.8 tok/s |
| Nano IQ2_S | 102,243 | 84.13, 84.59 s | 92.54, 92.56 s | 30.3, 28.4 tok/s | 26.5, 27.4 tok/s |
| Glimmer IQ3_XXS | 21,427 | 62.63 s | 62.12 s | 28.3 tok/s | 28.4 tok/s |

**RAM.** The first two columns cover the whole test. The last one is what Windows read from all drives during the longest prompt:

| | Most RAM in use, 64 GB PC | Lowest free RAM, 32 GB cap | Read from disk, 32 GB cap |
|---|---|---|---|
| Qwen4 IQ3_XXS | 40.8, 41.7 GiB | 7.9, 6.8 GiB | 1.04, 1.06 GiB |
| Qwen4 UD-Q4_K_XL | 46.7, 47.7 GiB | 3.3, 6.8 GiB | 45.71, 46.16 GiB |
| Nano IQ2_S | 48.4, 51.6 GiB | 0.4, 0.6 GiB | 18.16, 15.08 GiB |
| Glimmer IQ3_XXS | 27.0 GiB | 10.6 GiB | 0.0 GiB |

RAM in use is for the whole PC, so it includes Windows and my open programs.

**Writing code**, Codebench, 55 private Python tasks:

| | Average solved | Each run |
|---|---|---|
| Qwen4 IQ3_XXS | 38.8 | 38, 40, 36, 41 |
| Qwen4 UD-Q4_K_XL | 40.4 | 41, 36, 43, 42, 40 |
| Nano IQ2_S | 49.0 | 49 |
| Glimmer IQ3_XXS | 48.0 | 48 |

**Fixing code**, Plantbench, first 20 tasks with 3 planted bugs each:

| | RAM | Tasks solved | Bugs fixed | Thinking cut off | Time |
|---|---|---|---|---|---|
| Qwen4 IQ3_XXS | 32 GB | 11 of 20 | 38 of 60 | 12 | 30 min |
| Qwen4 UD-Q4_K_XL, run 1 | 64 GB | 8 of 20 | 36 of 60 | 14 | 47 min |
| Qwen4 UD-Q4_K_XL, run 2 | 64 GB | 10 of 20 | 34 of 60 | 13 | 44 min |
| Nano IQ2_S | 64 GB | 14 of 20 | 47 of 60 | 6 | 65 min |
| Glimmer IQ3_XXS | 64 GB | 17 of 20 | 55 of 60 | 4 | 115 min |

Thinking was cut off at 12,288 tokens, and the whole answer could be 16,384 tokens long.

## Setup

- RTX 3060 12 GB, 170 W power limit, undervolted
- Ryzen 5 5600, 64 GB DDR4-2666, Windows 11
- Strata 0.2.45 for all speed tests, vision off, temperature 0
- 128K window, and 32K for Glimmer so the whole model stays on the card
- Both Qwen4 files used the n-gram table from UD-Q4_K_XL (10.7 GiB). Strata's usual table for the IQ3_XXS file is bigger (20.3 GiB).

| Model | File |
|---|---|
| Qwen4 IQ3_XXS | [ISTA-DASLab GSQ-RCO](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF) |
| Qwen4 UD-Q4_K_XL | [Unsloth](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) |
| Nano IQ2_S | [ISTA-DASLab GSQ-RCO](https://huggingface.co/ISTA-DASLab/NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-GGUF) |
| Glimmer IQ3_XXS | [ISTA-DASLab GSQ-RCO](https://huggingface.co/ISTA-DASLab/Muse-Glimmer-1.5-30B-GSQ-RCO-GGUF) |

## Cap Windows at 32 GB

Run this in PowerShell as administrator, then restart. The number is how many MB to take away, not how many to keep. 32768 is for a
64 GB PC, so don't use it on a PC with 32 GB or less. If your drive uses BitLocker or device encryption, have your recovery key ready
first.

```
bcdedit /set '{current}' removememory 32768
```

Undo it, then restart again:

```
bcdedit /deletevalue '{current}' removememory
```

## Try the speed test yourself

You need Python and a running server. The first command runs the three short prompts. The second one also reads a long text file you
bring:

```
python scripts/speed_test.py
python scripts/speed_test.py my-long-file.txt
```

This is a simpler version of the script I used. My long text was a set of Strata's own Python files, so your token counts will differ.

## How the files fit together

- `speed/results.csv` has every prompt from every run: tokens, time to the first token, writing speed, lowest free RAM and disk reads.
- `speed/ram.csv` has the RAM once a second during every speed run.
- `speed/logs/` has Strata's engine log and server log for each run. The first line of each engine log has the settings the engine
  started with.
- `codebench/results.csv` and `plantbench/first-20.csv` have the result, tokens and time per task. The task numbers are the same as in
  the [256K folder](../mistral-5-nano-vs-qwen4-256k/).
- `telemetry/` has GPU and CPU readings from the tests on 30 December.
- `prompts/` has the three short prompts, and `scripts/chart.py` draws the picture at the top.

## What these logs don't cover

- A real 32 GB kit. It can be a bit faster or slower than my 64 GB kit with a cap.
- More than two speed runs. Glimmer has one with 64 GB and one with 32 GB.
- Why the second IQ3_XXS run at 32 GB was faster. It had more free RAM and more free graphics memory, so I can't say which one did it.
- Most of the quality scores at 32 GB. Only the IQ3_XXS bug-fixing run was made with the cap on. The writing-code runs are from 5 to 27
  December, on older versions and with 64 GB.
- Whether IQ3_XXS is better or worse than UD-Q4_K_XL. The runs overlap, and 11 against 8 and 10 can be luck.
- Glimmer in Strata for the coding tasks. Those two runs used llama.cpp.
- The coding tasks. They're private, so new models can't train on them.
