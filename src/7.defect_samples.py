import random
import json

input_path = "../data/model_summary.jsonl"
output_path = "../data/defect_samples_60.jsonl"

with open(input_path, "r", encoding="utf-8") as f_in:
    summaries = [json.loads(s) for s in f_in]

summaries = [s for s in summaries if s["status"] == "ok"]

random.seed(42)
candidates = random.sample(summaries, 60)

with open(output_path, "w", encoding="utf-8") as f_out:
    for s in candidates:
        f_out.write(json.dumps(s, ensure_ascii=False) + "\n")

print(f"{len(candidates)} from {len(summaries)}")