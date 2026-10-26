import csv
import json

model_summaries = "../data/model_summary.jsonl"
original_articles = "../data/private/eval_dataset.jsonl"
output_path = "../data/private/defect_candidates.csv"

with (open(model_summaries, "r", encoding="utf-8") as summaries_in,
      open(original_articles, "r", encoding="utf-8") as articles_in
):
    summaries = [json.loads(s) for s in summaries_in]
    articles = [json.loads(a) for a in articles_in]

articles_by_id = {a["id"]: a["text"] for a in articles}
not_matched = set()
rows = []

for s in summaries:
    idx = s["doc_id"]
    if idx not in articles_by_id:
        not_matched.add(idx)
        continue

    if s["status"] != "ok":
        continue

    rows.append({
        "id": idx,
        "text": articles_by_id[idx],
        "summary": s["summary"]
    })

with open(output_path, "w", newline="", encoding="utf-8") as f_out:
    fieldnames = ["id", "text", "summary"]
    writer = csv.DictWriter(f_out, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)
              

print(f"written: {len(rows)} / {len(summaries)}")
if not_matched:
    print(f"WARNING: {len(not_matched)} unmatched: {not_matched}")