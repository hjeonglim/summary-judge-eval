import json
from enum import Enum
from collections import Counter

raw_data = "../data/private/raw_eval_data_articles.jsonl"
rejected = "../data/private/rejected_articles.jsonl"
accepted = "../data/private/accepted_articles.jsonl"

class Rejection(str, Enum):
    DUPLICATE = "duplicate"
    TRANSCRIPT = "transcript"
    TOO_SHORT = "too_short"
    TOO_LONG = "too_long"
FILTER_WORDS = ("audio record.", "audio record")
seen = set()

def rejection_reason(article):
    if article["id"] in seen:
        return Rejection.DUPLICATE
    
    url = article["url"].strip().lower()
    text = article["text"].strip().lower() 
    if "podcast" in url or text.endswith(FILTER_WORDS):
        return Rejection.TRANSCRIPT
    
    wc = article["word_count"]
    if wc <= 150:
        return Rejection.TOO_SHORT
    if wc >= 1500:
        return Rejection.TOO_LONG
       
    return None
        
with (
        open(raw_data, "r", encoding="utf-8") as f_in,
        open(accepted, "w", encoding="utf-8") as f_accepted,
        open(rejected, "w", encoding="utf-8") as f_rejected
    ):
    data = [json.loads(line) for line in f_in]

    for article in data:
        reason = rejection_reason(article)
        if reason is None:
            f_accepted.write(json.dumps(article, ensure_ascii=False) + "\n")
            seen.add(article["id"])     
        else:
            article["rejection_reason"] = reason
            f_rejected.write(json.dumps(article, ensure_ascii=False) + "\n")
      
with (
        open(rejected, "r", encoding="utf-8") as f_rejected,
        open(accepted, "r", encoding="utf-8") as f_accepted
    ):
    rejected_d = [json.loads(l) for l in f_rejected]
    accepted_d = [json.loads(l) for l in f_accepted]
         
    rejected_count = Counter(d["rejection_reason"] for d in rejected_d)
    print(rejected_count)

    print(f"raw: {len(data)} | accepted: {len(accepted_d)} | rejected: {len(rejected_d)}")
    print(rejected_count)