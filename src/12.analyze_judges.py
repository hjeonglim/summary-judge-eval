import json
from collections import Counter

input_terra = "../data/judge_scores_gpt-5.6-terra.jsonl"
input_luna = "../data/judge_scores_gpt-5.6-luna.jsonl"

DIMENSIONS = ["faithfulness", "coverage", "conciseness", "coherence"]

with (
      open(input_terra, "r", encoding="utf-8") as terra_f,
      open(input_luna, "r", encoding="utf-8") as luna_f
  ):
    terra = [json.loads(r) for r in terra_f]
    luna = [json.loads(r) for r in luna_f]

# TEST_IDS = ["b22450b5829da75fffa20f2190fea198_clean",
#            "98706a1ffb8c696c7ca216ade3d5e66a_intrinsic_hallucination_subtle",
#            "ea4d8e6bb4d1ef08f437822ad37d1461_numeric_distortion_blatant"]

# terra_by_id = {t["id"]: t for t in terra if t["id"] in TEST_IDS}
# luna_by_id = {l["id"]: l for l in luna}

# for item_id in TEST_IDS:
#     t, l = terra_by_id[item_id], luna_by_id[item_id]
#     for dim in DIMENSIONS:
#         if t[f"score_{dim}"] != l[f"score_{dim}"]:
#             print(f"id: {item_id}, dim: {dim}, terra: {t[f"score_{dim}"]}, luna: {l[f"score_{dim}"]}, luna_notes: {l[f"notes_{dim}"]}")
#             print("===================")

print(f"{len(luna)} rows completed")
status_ok = [row for row in luna if row["status"] == "ok"]
unique_ids = set([row["id"] for row in luna])
print(f"{len(status_ok)} oks")
print(f"{len(unique_ids)} unique ids")