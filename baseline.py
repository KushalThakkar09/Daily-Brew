"""Assignment starter: send the entire knowledge base for every question."""
import json
import os
import time
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
MODEL = os.getenv("BREW_MODEL", "qwen-local")
ENDPOINT = os.getenv("BREW_MODEL_URL", "http://127.0.0.1:18183/v1/chat/completions")
SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew coffee.
Answer ONLY using the knowledge base below. If the answer is not in it, say
you are not sure and offer to connect the customer to the support team.
Never give medical advice.

KNOWLEDGE BASE:
{kb}
"""


def load_kb():
    return "".join(p.read_text(encoding="utf-8") + "\n" for p in sorted((ROOT / "kb").glob("*.txt")))


def call_llm(system, user):
    payload = {"model": MODEL, "messages": [{"role": "system", "content": system},
               {"role": "user", "content": user}], "temperature": 0, "max_tokens": 144}
    headers = {"Content-Type": "application/json"}
    if os.getenv("BREW_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["BREW_API_KEY"]
    req = Request(ENDPOINT, data=json.dumps(payload).encode(), headers=headers)
    with urlopen(req, timeout=150) as response:
        data = json.load(response)
    usage = data["usage"]
    return data["choices"][0]["message"]["content"].strip(), usage["prompt_tokens"], usage["completion_tokens"]


def result(question, text, tok_in, tok_out, start, route, sources):
    return {"question": question, "answer": text, "input_tokens": tok_in,
            "output_tokens": tok_out, "latency_s": round(time.perf_counter() - start, 4),
            "route": route, "sources": sources}


def answer(question):
    start = time.perf_counter()
    kb = load_kb()
    text, tok_in, tok_out = call_llm(SYSTEM_PROMPT.format(kb=kb), question)
    return result(question, text, tok_in, tok_out, start, "Full knowledge base",
                  [p.stem for p in sorted((ROOT / "kb").glob("*.txt"))])


def questions():
    return (ROOT / "eval/questions.txt").read_text(encoding="utf-8").splitlines()


def save(name, data):
    path = ROOT / name
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


if __name__ == "__main__":
    results = [answer(q) for q in questions()]
    save("results_baseline.json", results)
    print("done:", len(results), "questions")
