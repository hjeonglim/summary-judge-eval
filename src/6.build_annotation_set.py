import json
from collections import Counter

model_summaries = "../data/model_summary.jsonl"
original_articles = "../data/eval_dataset.jsonl"
output_path = "../data/annotation_pool.jsonl"

with (open(model_summaries, "r", encoding="utf-8") as summaries_in,
      open(original_articles, "r", encoding="utf-8") as articles_in
):
    summaries = [json.loads(s) for s in summaries_in]
    articles = [json.loads(a) for a in articles_in]

articles_by_id = {a["id"]: a["text"] for a in articles}
not_matched = set()
written = 0

with open(output_path, "w", encoding="utf-8") as f_out:
    for s in summaries:
        idx = s["doc_id"]
        if idx in articles_by_id:
            if s["status"] != "ok":
                continue

            result = {
                "id": idx,
                "text": articles_by_id[idx],
                "summary": s.get("summary", None)
            }

            f_out.write(json.dumps(result, ensure_ascii=False) + "\n")
            written += 1
        else:
            not_matched.add(idx)

print(f"written: {written} / {len(summaries)}")
if not_matched:
    print(f"WARNING: {len(not_matched)} unmatched: {not_matched}")

