import re
import random
import json
import csv
from collections import Counter

summaries_path = "../data/model_summary.jsonl"
defect_eligibilities = "../data/private/summary_defect_targets.csv"
articles_path = "../data/private/eval_dataset.jsonl"

with open(summaries_path, "r", encoding="utf-8") as f_in:
    summaries = [json.loads(s) for s in f_in]

summaries = [s for s in summaries if s["status"] == "ok"]
remained = summaries[:]

# Check if sentences with numbers and long enough sentences to make distortion
num_pattern = r'[-+]?\d*\.\d+|\d+'
sentence_pattern = r'[^.!?]+[.!?](?=\s|$)'
for s in remained:
    s["number_count"] = len(re.findall(num_pattern, s["summary"]))
    s["sentence_count"] = len(re.findall(sentence_pattern, s["summary"]))

NUMERIC_DISTORTION = "numeric_distortion"
OMISSION = "omission"
EXTRINSIC = "extrinsic_hallucination"
INTRINSIC = "intrinsic_hallucination"
VERBOSITY = "verbosity"

def without(pool, picked):
    return [s for s in pool if s not in picked]

random.seed(42)

# Box 1: numeric distortion (needs numbers)
eligible = [s for s in remained if s["number_count"] >= 3]
picked_numbers = random.sample(eligible, 12)
remained = without(remained, picked_numbers)

# Box 2: Omission (needs several facts)
eligible = [s for s in remained if s["sentence_count"] >= 4]
picked_omission = random.sample(eligible, 12)
remained = without(remained, picked_omission)

# Box 3 - 5: No eligibility filter
picked_extrinsic = random.sample(remained, 12)
remained = without(remained, picked_extrinsic)

picked_intrinsic = random.sample(remained, 12)
remained = without(remained, picked_intrinsic)

picked_verbose = random.sample(remained, 12)
remained = without(remained, picked_verbose)

# Tag every box
for s in picked_numbers: s["damage_type"] = NUMERIC_DISTORTION
for s in picked_omission: s["damage_type"] = OMISSION
for s in picked_extrinsic: s["damage_type"] = EXTRINSIC
for s in picked_intrinsic: s["damage_type"] = INTRINSIC
for s in picked_verbose: s["damage_type"] = VERBOSITY

picked_data = (picked_numbers + picked_intrinsic + picked_extrinsic + picked_omission + picked_verbose)


# Add article text
with open(articles_path, "r", encoding="utf-8") as f_text:
    texts = [json.loads(text) for text in f_text]
texts_by_id = {t["id"]: t["text"] for t in texts}
for d in picked_data:
    d["original_text"] = texts_by_id[d["doc_id"]]
    d["original_summary"] = d["summary"]

assert len(picked_data) == 60
unique_data = len({d["doc_id"] for d in picked_data}) 
assert unique_data == 60, f"expected 60 unique summaries, got {unique_data} - some summary is in two boxes"
print("both checks passed — 60 unique summaries")
print("damage_type counts: ", Counter(d["damage_type"] for d in picked_data))

fieldnames = ["doc_id", "damage_type", "severity", "original_summary", "defected_summary", "original_text", "injected_text", "verified"]

with open(defect_eligibilities, "w", encoding="utf-8") as f_out:
    writer = csv.DictWriter(f_out, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(picked_data)

print(f"60 data written successfuly on {defect_eligibilities}")