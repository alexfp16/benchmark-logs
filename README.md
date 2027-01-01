# Benchmark logs

Raw logs, prompts and telemetry behind the local LLM tests on my YouTube channel. Everything runs on one PC with an
RTX 3060 12 GB, so if you have a similar card you can rerun the speed tests and compare.

| Video | Folder |
|---|---|
| [Muse Glimmer 1.5 30B on RTX 3060 12GB](https://youtu.be/gQc8XtuKOhk) | [muse-glimmer-1.5-30b](muse-glimmer-1.5-30b/) |
| [New local LLMs vs Claude Haiku 5.5 on 12GB](https://youtu.be/NXsVC9q6KCo) | [local-models-vs-haiku-5.5](local-models-vs-haiku-5.5/) |
| [Mistral 5 Nano vs Qwen4 at 256K on 12GB](https://youtu.be/4dSobW4ra7A) | [mistral-5-nano-vs-qwen4-256k](mistral-5-nano-vs-qwen4-256k/) |
| [Best local LLM for 32GB RAM and a 12GB GPU](https://youtu.be/WINktklbZp8) | [32gb-ram-which-model](32gb-ram-which-model/) |
| [Mistral 5 Nano vs Muse Glimmer 1.5 for 2027](https://youtu.be/q2oFAP4P1jU) | [mistral-5-nano-vs-muse-glimmer-1.5](mistral-5-nano-vs-muse-glimmer-1.5/) |

## What's in a folder

- `speed/`: one table with every speed test, plus the server log each number came from
- `whole-programs/`: checks passed, tokens and time for every try at three big programs, in the folder that has it
- `codebench/`: the result, tokens and time for every coding task, plus the server logs
- `plantbench/`: the same for my bug-fixing tasks, in the folders that have it
- `long-chat/` and `chat-switching/`: tokens and time for every reply in one long coding chat, and what happens when you leave a long
  chat and come back, in the folder that has them
- `telemetry/`: GPU and CPU readings about once a second during the tests, logged by a separate Raspberry Pi
- `prompts/` and `scripts/`: what you need to rerun the speed tests

## What's left out

- **The coding tasks.** Codebench, Plantbench and the whole programs are my private benchmarks. If the tasks were public, new models
  could train on them and the scores would stop meaning anything. You get numbered results, and you have to take my word for the tasks themselves.
- **The long chat's requests and answers**, for the same reason.
- **Local folder paths and other apps.** I removed the folder part of file paths, and the telemetry lists only the model
  server's VRAM, not what else was open.
