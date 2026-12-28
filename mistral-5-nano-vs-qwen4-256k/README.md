# Mistral 5 Nano vs Qwen4 with a 256K window on an RTX 3060 12 GB

Logs for this video: [Mistral 5 Nano vs Qwen4 at 256K: Can IQ2_S Win on 12GB?](https://youtu.be/4dSobW4ra7A)

![Tokens written and tokens in the chat over time, for all three models](long-chat/long-chat.png)

All three models got the same 13 requests in one coding chat. Qwen4 writes the fastest, but it wrote more than twice as much, so it
finished last. Mistral 5 Nano is also called NemoChonk 95B, and that's the name you'll see in the logs.

## Results

**One long coding chat**, 13 requests in Pi 1.10.0, one run each:

| | Window | Time | Tokens written | Average writing speed | Biggest context | Code checks | Memory checks | Compactions |
|---|---|---|---|---|---|---|---|---|
| Nano IQ2_S | 256K | 31.3 min | 72,034 | 47.4 tok/s | 190,390 | 13 of 13 | 25 of 25 | 0 |
| Nano Ultra | 256K | 34.9 min | 54,036 | 30.8 tok/s | 177,595 | 13 of 13 | 25 of 25 | 0 |
| Qwen4 UD-Q4_K_XL | 256K | 49.8 min | 168,882 | 74.6 tok/s | 249,757 | 13 of 13 | 23 of 25 | 1 |
| Qwen4 UD-Q4_K_XL | 64K | 127.4 min | 350,952 | 86.4 tok/s | 61,317 | 13 of 13 | 23 of 25 | 27 |

The memory checks test rules I gave at the start and changed halfway. Qwen4 misread one new date format, and that cost it both
checks in both runs.

**Where the minutes went:**

| | Window | Writing | Waiting for the first token | Compaction | Tools and the rest |
|---|---|---|---|---|---|
| Nano IQ2_S | 256K | 25.3 | 3.8 | 0.0 | 2.2 |
| Nano Ultra | 256K | 29.3 | 3.1 | 0.0 | 2.5 |
| Qwen4 UD-Q4_K_XL | 256K | 37.7 | 3.3 | 1.1 | 7.7 |
| Qwen4 UD-Q4_K_XL | 64K | 67.7 | 11.0 | 41.8 | 6.9 |

**Leaving a long chat and coming back.** The same text for everyone, which is 186,215 tokens for Nano and 199,024 for Qwen4:

| | Chat cache | Reading it from zero | Coming back to it | Lowest free RAM |
|---|---|---|---|---|
| Nano IQ2_S | default | 243.6 s | 0.8, 0.9, 0.8 s | 17.4 GiB |
| Nano Ultra | default | 156.7 s | 156.6, 156.9, 156.7 s | 6.2 GiB |
| Nano Ultra | 3072 MiB | 156.7 s | 0.9, 1.0 s | 4.2 GiB |
| Qwen4 UD-Q4_K_XL | default | 120.2 s | 0.7, 0.7, 0.7 s | 17.3 GiB |

Strata keeps your other chats in spare RAM. With Ultra loaded it set aside 1.8 GiB, and this chat needed about 2.1 GiB, so it read
the whole chat again. Giving it 3 GiB fixed that. It only matters if you switch between long chats.

**Writing code**, Codebench, 55 private Python tasks:

| | Solved | Runs |
|---|---|---|
| Nano Ultra | 50 | 1 |
| Nano IQ2_S | 49 | 1 |
| Qwen4 UD-Q4_K_XL | 40.4 | average of 5 |

**Fixing code**, Plantbench, first 20 tasks with 3 planted bugs each:

| | Token limit | Tasks solved | Bugs fixed | Thinking cut off | Time |
|---|---|---|---|---|---|
| Nano Ultra | 16,384 | 17 of 20 | 56 of 60 | 6 | 91 min |
| Nano IQ2_S | 16,384 | 14 of 20 | 47 of 60 | 6 | 65 min |
| Qwen4 UD-Q4_K_XL, run 1 | 16,384 | 8 of 20 | 36 of 60 | 14 | 47 min |
| Qwen4 UD-Q4_K_XL, run 2 | 16,384 | 10 of 20 | 34 of 60 | 13 | 44 min |
| Nano IQ2_S | 32,768 | 19 of 20 | 59 of 60 | 1 | 73 min |
| Qwen4 UD-Q4_K_XL | 32,768 | 13 of 20 | 49 of 60 | 12 | 73 min |

**Fixing code, hard 8**, with one vague bug report for all three bugs:

| | Tasks solved | Bugs fixed | Time |
|---|---|---|---|
| Nano Ultra | 2 of 8 | 15 of 24 | 56 min |
| Nano IQ2_S | 2 of 8 | 13 of 24 | 35 min |
| Qwen4 UD-Q4_K_XL | 0 of 8 | 6 of 24 | 21 min |

## Setup

- RTX 3060 12 GB, 170 W power limit, undervolted
- Ryzen 5 5600, 64 GB DDR4-2666, Windows 11
- Strata 0.2.44 for the long chats, the chat switching and all new coding runs. Ultra's coding runs and most of Qwen4's are older, on
  Strata 0.2.27 to 0.2.41.
- High reasoning effort, vision off, and each model's own sampling settings
- Nano ran without a draft model. Qwen4 used Strata's default drafting.
- Compaction was on for Qwen4 and off for Nano, which never got close to filling the window.

| Model | File |
|---|---|
| Nano IQ2_S | [ISTA-DASLab GSQ-RCO IQ2_S](https://huggingface.co/ISTA-DASLab/NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-GGUF) |
| Nano Ultra | Strata Ultra pack |
| Qwen4 | [Unsloth UD-Q4_K_XL](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) |

Nano IQ2_S:

```
strata launch --family nemochonk --model gsq-rco-iq2_s --model-path "path\to\NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-IQ2_S.gguf" --context 256k --vision off --mtp off --tune skip
```

Nano Ultra. Leave out the last setting to get Strata's default cache:

```
strata launch --family nemochonk --model ultra --context 256k --vision off --mtp off --tune skip --set conversation-cache-mib=3072
```

Qwen4. The other runs used `--context 64k`:

```
strata launch --family qwen4-35b-a3b --model ud-q4_k_xl --context 256k --effort high --vision off --tune skip
```

## Try the chat switching yourself

You need Python and a running server. Bring any long text file, for example a lot of code joined into one file:

```
python scripts/chat_switch.py my-long-file.txt
```

It reads the file into one long chat, asks something in a new chat, and comes back three times. If "from cache" is near zero when it
comes back, your server read the whole chat again. Use `--chars` for a smaller chat if your window is smaller, and `--url` if your
server isn't on port 8080.

This is a simpler version of the script I used. Mine also logged RAM and used a fixed text, so your token counts will differ.

## How the files fit together

- `long-chat/summary.csv` has the totals, and `long-chat/requests.csv` has the time and tokens for each of the 13 requests.
- `long-chat/replies-qwen4-256k.csv` and the three files next to it have one row per reply: tokens read, tokens from the cache, tokens
  written, seconds to the first token and writing speed. The tokens written add up to the totals above.
- `long-chat/compactions.csv` has every compaction, with its length and the context before and after.
- `chat-switching/results.csv` has every step of the switching test, and `chat-switching/ram.csv` has free RAM every two seconds.
- `codebench/results.csv`, `plantbench/first-20.csv` and `plantbench/hard-8.csv` have the result, tokens and time per task. The task
  numbers are the same as in the [Haiku folder](../local-models-vs-haiku-5.5/), which has the logs for the older runs.
- The `logs` folders have Strata's own engine logs for each run.
- `telemetry/` covers all the runs from 26 and 27 December.
- `scripts/chart.py` draws the picture at the top from these files.

## What these logs don't cover

- The 13 requests, the rules, the checks and the answers. They're private, like my coding tasks, so new models can't train on them.
- One run per model for the long chat. The exact minutes will change from run to run.
- The chat was easy enough that every model passed all the code checks. It shows who finishes sooner, not who codes better.
- Not a pure speed race. Drafting, sampling and compaction settings differ between the models.
- `--mtp off` only turns off the draft model. Strata still used its text lookup drafting for IQ2_S, and not for Ultra. About 14% of
  IQ2_S's tokens in the long chat came from it.
- A browser was open during Qwen4's switching test and closed for the others. It had about 3 GiB less free RAM before loading, so its
  numbers may be slightly worse than they could be.
- My reading of the seven tasks Ultra solved and IQ2_S didn't. I can't show the answers without showing the tasks.
- The 50 of 55 for the official MXFP4 file. That run is from an earlier video.
- Part of IQ2_S's jump from 14 to 19 is probably luck.
- I only tested this with 64 GB of RAM.
