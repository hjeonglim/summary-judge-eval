import csv
import difflib

input_path = "../data/private/summaries_with_defects.csv"

with open(input_path, "r", encoding="utf-8") as f_input:
    data = list(csv.DictReader(f_input))

for r in data:
    original = r["original_summary"].split()
    defect = r["defected_summary"].split()
    diff = [d for d in difflib.ndiff(original, defect) if d.startswith(("+ ", "- "))]
    # print(f"{r["doc_id"]} [{r["damage_type"]} / {r["severity"]}]")
    for d in diff:
        if r["damage_type"] == "intrinsic_hallucination":
            print(" ", d)
        