"""Does a long chat come back from the cache after you use another chat?

Works with any OpenAI-style server. It builds one long chat from a text file of yours, reads it from zero, then switches
to a short new chat and back, three times. If "from cache" is near zero on a return, the server read the whole chat again.

Usage: python chat_switch.py my-long-file.txt [--chars 700000] [--url http://127.0.0.1:8080]
Code is roughly 4 characters per token, so 700,000 characters is about 180K tokens. Stay below your context window.
"""
import argparse, json, time, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("text", help="any long text file: code, a book, your own notes")
ap.add_argument("--chars", type=int, default=700000, help="how much of the file to use")
ap.add_argument("--url", default="http://127.0.0.1:8080")
ap.add_argument("--returns", type=int, default=3)
a = ap.parse_args()
CODES = {"alpha": "7319", "bravo": "2846", "charlie": "9052", "delta": "4671", "echo": "1388"}
PARTS = 20

text = open(a.text, encoding="utf-8", errors="ignore").read()[: a.chars]
size, chat = len(text) // PARTS, []
for i in range(PARTS):
    # five small notes with codes are spread over the chat, to check that the model really has all of it
    note = "".join(f"\nNote: the {k} code is {v}.\n" for j, (k, v) in enumerate(CODES.items()) if i == j * (PARTS - 1) // (len(CODES) - 1))
    chat += [{"role": "user", "content": f"Part {i + 1}:{note}\n{text[i * size:(i + 1) * size]}"}, {"role": "assistant", "content": f"I have read part {i + 1}."}]
model = json.load(urllib.request.urlopen(a.url + "/v1/models", timeout=20))["data"][0]["id"]
print(f"{model}: {len(text):,} characters")
print(f"{'step':<14}{'prompt':>9}{'from cache':>12}{'first token':>13}  codes right")


def ask(step, messages, long=True):
    body = {"model": model, "messages": messages, "stream": True, "stream_options": {"include_usage": True}, "max_tokens": 3000, "temperature": 0, "reasoning_effort": "low"}
    req = urllib.request.Request(a.url + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    start, first, out, usage = time.time(), None, "", {}
    with urllib.request.urlopen(req, timeout=1800) as r:
        for line in r:
            if not line.startswith(b"data: ") or b"[DONE]" in line:
                continue
            d = json.loads(line[6:])
            usage = d.get("usage") or usage
            for c in d.get("choices", []):
                x = c.get("delta", {})
                if first is None and (x.get("content") or x.get("reasoning_content") or x.get("reasoning")):
                    first = time.time()
                out += x.get("content") or ""
    cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens")
    right = f"{sum(v in out for v in CODES.values())}/5" if long else ""
    print(f"{step:<14}{usage.get('prompt_tokens', 0):>9}{'not given' if cached is None else cached:>12}{(first or time.time()) - start:>11.1f} s  {right}", flush=True)
    return out


def long_chat(step, question):
    chat.append({"role": "user", "content": question})
    chat.append({"role": "assistant", "content": ask(step, chat) or "(none)"})


ask("warm-up", [{"role": "user", "content": "Say hello."}], long=False)
long_chat("cold read", "The parts contained five notes with codes (alpha, bravo, charlie, delta, echo). List each name with its code, nothing else.")
for i in range(1, a.returns + 1):
    ask(f"other chat {i}", [{"role": "user", "content": f"In one sentence, what is the number {i} known for?"}], long=False)
    long_chat(f"return {i}", "List the five names with their codes once more, nothing else.")
