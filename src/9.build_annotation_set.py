import csv
import json
import random

defects_input = "../data/private/summaries_with_defects.csv"
summaries_input = "../data/model_summary.jsonl"
articles_input = "../data/private/eval_dataset.jsonl"
annotation_output = "../data/private/annotation_set.csv"
annotation_mapping = "../data/annotation_mapping.csv"

DEFECT_TYPES = ["numeric_distortion", "intrinsic_hallucination",
                "extrinsic_hallucination", "omission", "verbosity"]

random.seed(42)

# --- load everything first ---
with open(defects_input, "r", encoding="utf-8") as f:
    defects = list(csv.DictReader(f))

with open(summaries_input, "r", encoding="utf-8") as f:
    summaries = [json.loads(l) for l in f]
summaries = [s for s in summaries if s["status"] == "ok"]

with open(articles_input, "r", encoding="utf-8") as f:
    articles_by_id = {a["id"]: a["text"] for a in (json.loads(l) for l in f)}

# --- pick 20 defects: 2 per bucket ---
picked_defects = []
for damage_type in DEFECT_TYPES:
    for severity in ["blatant", "subtle"]:
        bucket = [d for d in defects
                  if d["damage_type"] == damage_type and d["severity"] == severity]
        picked_defects.extend(random.sample(bucket, 2))

assert len(picked_defects) == 20

used_article_ids = {d["doc_id"] for d in picked_defects}

# --- pick 50 clean from non-overlapping articles ---
eligible_clean = [s for s in summaries if s["doc_id"] not in used_article_ids]
picked_clean = random.sample(eligible_clean, 50)

# --- combine into one pool with full info, then shuffle ---
pool = []
for d in picked_defects:
    pool.append({
        "doc_id": d["doc_id"],
        "article": articles_by_id[d["doc_id"]],
        "summary": d["defected_summary"],
        "is_defective": "yes",
        "damage_type": d["damage_type"],
        "severity": d["severity"],
    })
for s in picked_clean:
    pool.append({
        "doc_id": s["doc_id"],
        "article": articles_by_id[s["doc_id"]],
        "summary": s["summary"],
        "is_defective": "no",
        "damage_type": "",
        "severity": "",
    })

random.shuffle(pool)

# --- assign item ids AFTER shuffle ---
for idx, item in enumerate(pool):
    item["item_id"] = f"item_{idx+1:02d}"

# --- annotator file: no ids/defect info leaked ---
annot_fields = ["item_id", "article", "summary",
                "faithfulness", "coverage", "conciseness", "coherence", "notes"]
with open(annotation_output, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=annot_fields,
                            extrasaction="ignore", restval="")
    writer.writeheader()
    writer.writerows(pool)

# --- private mapping: the answer key ---
map_fields = ["item_id", "doc_id", "is_defective", "damage_type", "severity"]
with open(annotation_mapping, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=map_fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(pool)

print(f"annotation set: {len(pool)} items (20 defective, 50 clean)") 