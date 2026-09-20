import json
from collections import Counter

input_path = "../data/judge_scores_gpt-5.6-terra.jsonl"

with open(input_path, "r", encoding="utf-8") as f:
    data = [json.loads(r) for r in f]

print(f"{len(data)} rows completed")
status_ok = [row for row in data if row["status"] == "ok"]
unique_ids = set([row["id"] for row in data])
print(f"{len(status_ok)} oks")
print(f"{len(unique_ids)} unique ids")