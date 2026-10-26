import json
import statistics
from collections import Counter


input_path = "../data/private/eval_dataset.jsonl"

with open(input_path, "r", encoding="utf-8") as f:
    data = [json.loads(l) for l in f]
    
    # check word_count distribution
    wc = [a["word_count"] for a in data]
    max_len_article = max(wc)
    min_len_article = min(wc)
    mean_len_article = statistics.mean(wc)
    median_len_article = statistics.median(wc)

    # news sources
    source_dist = Counter(a["source"].split("_")[0] for a in data)
