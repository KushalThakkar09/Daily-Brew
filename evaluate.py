"""Alternate run order to reduce warm-up bias. Use a single local model."""
import time
from datetime import datetime, timezone
import baseline
import buddy


def run():
    questions = baseline.questions()
    sets = {"baseline": [], "optimized": []}
    functions = {"baseline": baseline.answer, "optimized": buddy.answer}
    for index, q in enumerate(questions):
        for name in (("baseline", "optimized") if index % 2 == 0 else ("optimized", "baseline")):
            sets[name].append(functions[name](q))
            print(index+1, name, sets[name][-1]["latency_s"], flush=True)
    for name, records in sets.items():
        baseline.save("results_" + name + ".json", records)
    baseline.save("run.json", {"finished_utc": datetime.now(timezone.utc).isoformat(),
                  "model":baseline.MODEL,"questions": len(questions),"temperature":0,
                  "max_output_tokens":144,"measurement":"One sequential pass, alternating which version runs first."})


if __name__ == "__main__":
    run()
