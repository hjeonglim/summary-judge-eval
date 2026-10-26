import csv
import json

defects_input = "../data/private/summaries_with_defects.csv"
eval_dataset = "../data/private/eval_dataset.jsonl"
summaries_input = "../data/model_summary.jsonl"
judge_set = "../data/private/judge_set.jsonl" 

# --- Load everything first ---
with open(defects_input, "r", encoding="utf-8") as f:
    defects = list(csv.DictReader(f))

with open(summaries_input, "r", encoding="utf-8") as f:
    summaries = [json.loads(line) for line in f if line.strip()]

with open(eval_dataset, "r", encoding="utf-8") as f:
    articles = {a["id"]: a["text"] for a in (json.loads(l) for l in f)}

# --- Combine into one pool with full info ---
pool = []

for s in summaries:
    pool.append({
        "id": f"{s['doc_id']}_clean",
        "doc_id": s["doc_id"],
        "article": articles[s["doc_id"]],
        "summary": s["summary"],
        "is_defective": False,
        "damage_type": None,
        "severity": None
    })

for d in defects:
    pool.append({
        "id": f"{d['doc_id']}_{d['damage_type']}_{d['severity']}",
        "doc_id": d["doc_id"],
        "article": d["original_text"],
        "summary": d["defected_summary"],
        "is_defective": True,
        "damage_type": d["damage_type"],
        "severity": d["severity"]
    })

# --- Judge file ---
with open(judge_set, "w", encoding="utf-8") as f:
    for p in pool:
        f.write(json.dumps(p, ensure_ascii=False) + "\n")

with open(judge_set, "r", encoding="utf-8") as f:
    data = [json.loads(line) for line in f if line.strip()]
assert len(data) == 200