"""Generate the UI dataset and README table from a content-bound review."""
import hashlib
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
def read(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))

def digest(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def generate():
    review = read("eval/grades.json")
    raw = {k: read("results_"+k+".json") for k in ("baseline","optimized")}
    expected = [s.split(". ",1)[1] for s in (ROOT/"eval/expected.md").read_text(encoding="utf-8").splitlines() if s[:1].isdigit()]
    if len(expected)!=15:
        raise ValueError("Expected 15 rubric lines")
    rows = [{"question":r["question"],"expected":expected[i]} for i,r in enumerate(raw["baseline"])]
    summary = []
    for key,records in raw.items():
        if digest("results_"+key+".json") != review[key]["sha256"]:
            raise ValueError("Answers have changed. Review and bind the new grades before reporting.")
        if len(records)!=15 or len(review[key]["grades"])!=15:
            raise ValueError("Expected 15 answers and 15 grades")
        for row, record, (good,note) in zip(rows,records,review[key]["grades"]):
            if row["question"]!=record["question"]:
                raise ValueError("Question mismatch")
            row[key]={**record,"good":good,"note":note}
        tin=mean(r["input_tokens"] for r in records)
        tout=mean(r["output_tokens"] for r in records)
        summary.append({"version":key.title(),"input":round(tin,1),"output":round(tout,1),
                        "latency":round(mean(r["latency_s"] for r in records),2),
                        "good":sum(g for g,n in review[key]["grades"]),
                        "projected_inr":round((tin*20+tout*80)/1000,2)})
    method="Qwen2.5-1.5B-Instruct Q4_K_M, served locally via llama.cpp. One alternating pass, 15 questions per version. Grades are a Codex review against the prewritten rubric."
    note="¹ Illustrative hosted rates: ₹20 per million input tokens and ₹80 per million output tokens. Projected ₹/1,000 = (mean input × 20 + mean output × 80) / 1,000. Local API fees were ₹0 for both runs. Hardware and electricity are excluded."
    (ROOT/"eval/report.json").write_text(json.dumps({"method":method,"cost_note":note,"summary":summary,"rows":rows},ensure_ascii=False,indent=2),encoding="utf-8")
    lines=["| Version | Mean input tokens | Mean output tokens | Mean latency (s) | Good / 15 | Projected ₹ / 1,000 |",
           "|---|---:|---:|---:|---:|---:|"]
    lines.extend("| {version} | {input} | {output} | {latency} | {good} | {projected_inr} |".format(**s) for s in summary)
    path=ROOT/"README.md"
    original=path.read_text(encoding="utf-8")
    begin,end="<!-- scores:start -->","<!-- scores:end -->"
    before,rest=original.split(begin,1)
    _,after=rest.split(end,1)
    path.write_text(before+begin+"\n\n"+"\n".join(lines)+"\n\n"+method+"\n\n"+note+"\n\n"+end+after,encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False))

if __name__=="__main__":
    generate()
