import json
import random

input_path = "../data/private/accepted_articles.jsonl"
output_path = "../data/private/eval_dataset.jsonl"

with (
    open(input_path, "r", encoding="utf-8") as f_input,
    open(output_path, "w", encoding="utf-8") as f_output,
    ):
    data = [json.loads(l) for l in f_input]
    random.seed(42)
    selected = random.sample(data, 150)

    for article in selected:
        f_output.write(json.dumps(article, ensure_ascii=False) + "\n")

