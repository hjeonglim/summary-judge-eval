import os
import json
import time
from pathlib import Path
from datetime import datetime, timezone
from openai import OpenAI, RateLimitError, APIConnectionError, APITimeoutError
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

JUDGE_MODEL = "gpt-5.6-terra"
PROMPT = "judge_prompt_v2"
REASONING_EFFORT = "low"
LIMIT = None                  # cost test. None = full run.
SLEEP_SEC = 4
MAX_OUTPUT_TOKENS = 2000
MAX_RETRIES = 3

# Open AI's pricing - standard (short-context) rates
# --- Tera ---
PRICE_IN_PER_M = 2.00
PRICE_CACHED_IN_PER_M = 0.20
PRICE_OUT_PER_M = 12.00
# --- Luna ---
# PRICE_IN_PER_M = 0.20
# PRICE_CACHED_IN_PER_M = 0.02
# PRICE_OUT_PER_M = 1.20

DIMENSIONS = ["faithfulness", "coverage", "conciseness", "coherence"]

judge_set = "../data/judge_set.jsonl"
prompt_path = f"../prompts/{PROMPT}.txt"
output_path = f"../data/judge_scores_{JUDGE_MODEL}.jsonl"

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# --- schema ---
class DimensionEval(BaseModel):
   notes: str
   score: int

class JudgeOutput(BaseModel):
   faithfulness: DimensionEval
   coverage: DimensionEval
   conciseness: DimensionEval
   coherence: DimensionEval

# --- load ---
with open(judge_set, "r", encoding="utf-8") as f:
    data = [json.loads(line) for line in f]

prompt = Path(prompt_path).read_text(encoding="utf-8")

def create_prompt(row):
  return (prompt
            .replace("{article_text}", row["article"])
            .replace("{summary_text}", row["summary"])
  )

def call_judge(row):
    """One API call with retry on transient errors. Returns (completion, latency)."""
    for attempt in range(MAX_RETRIES):
        try:
            t0 = time.perf_counter()
            completion = client.chat.completions.parse(
                model=JUDGE_MODEL,
                reasoning_effort=REASONING_EFFORT,
                max_completion_tokens=MAX_OUTPUT_TOKENS,
                messages=[{"role": "user", "content": create_prompt(row)}],
                response_format=JudgeOutput
            )
            latency = time.perf_counter() - t0
            return completion, latency
        except (RateLimitError, APIConnectionError, APITimeoutError) as e:
            wait = 2 ** attempt * 5
            print(f"transient error ({type(e).__name__}), retry in {wait}")
            time.sleep(wait)
    raise RuntimeError(f"gave up after {MAX_RETRIES} retries")

def usage_meta(completion, latency):
    u = completion.usage
    cached = (getattr(u.prompt_tokens_details, "cached_tokens", None) or 0)
    thought = (getattr(u.completion_tokens_details, "reasoning_tokens", None) or 0)
    cost = ((u.prompt_tokens - cached) * PRICE_IN_PER_M 
            + cached * PRICE_CACHED_IN_PER_M 
            + u.completion_tokens * PRICE_OUT_PER_M) / 1_000_000

    return {
       "finish_reason": completion.choices[0].finish_reason,
       "input_tokens": u.prompt_tokens,
       "cached_input_tokens": cached,
       "output_tokens": u.completion_tokens,
       "thought_tokens": thought,
       "cost_usd": round(cost, 6),
       "latency_sec": round(latency, 3),
       "raw_response": completion.choices[0].message.content
    }

def score_dict(parsed):
    out = {}
    for dim in DIMENSIONS:
        d = getattr(parsed, dim)
        if d.score not in (1, 2, 3, 4, 5):
            raise ValueError(f"{dim} score out of range: {d.score}")
        out[f"score_{dim}"] = d.score
        out[f"notes_{dim}"] = d.notes
    return out

def write_row(row_dict):
    with open(output_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row_dict, ensure_ascii=False) + "\n")

# --- resume: only skip rows that succeeded ---
done_ids = set()
try:
   with open(output_path, "r", encoding="utf-8") as f:
      done_ids = {r["id"] for r in map(json.loads, f) if r.get("status") == "ok"}
except FileNotFoundError:
   pass
print(f"{len(done_ids)} already done.")

todo = [r for r in data if r["id"] not in done_ids]
if LIMIT:
   todo = todo[:LIMIT]
print(f"Scoring {len(todo)} rows.") 

# --- run ---
total_cost = 0.0
for n, row in enumerate(todo, 1):
    base = {
       "id": row["id"],
       "model": JUDGE_MODEL,
       "prompt_version": PROMPT,
       "reasoning_effort": REASONING_EFFORT,
       "timestamp": datetime.now(timezone.utc).isoformat()
    }
   
    try:
       completion, latency = call_judge(row)
    except Exception as e:
        print(f"api_error {row['id']}: {e}")
        write_row({**base, "status": "api_error", "error": str(e)})
        time.sleep(SLEEP_SEC)
        continue     

    meta = usage_meta(completion, latency)
    total_cost += meta["cost_usd"]
    msg = completion.choices[0].message
    
    if msg.refusal or msg.parsed is None:
        err = msg.refusal or f"no parsed output (finish_reason={meta['finish_reason']})"
        print(f"[{n}/{len(todo)}] {row['id']} -> parse_error: {err}")
        write_row({**base, **meta, "status": "parse_error", "error": err})
        time.sleep(SLEEP_SEC)
        continue   

    try:
        scores = score_dict(msg.parsed)
    except ValueError as e:
        print(f"[{n}/{len(todo)}] {row['id']} -> parse_error: {e}")
        write_row({**base, **meta, "status": "parse_error", "error": str(e)})
        time.sleep(SLEEP_SEC)
        continue       

    write_row({**base, **meta, **scores, "status": "ok"})
    print(f"[{n}/{len(todo)}] {row['id']} -> ok  ${meta['cost_usd']:.4f}  {meta['latency_sec']}s")

    time.sleep(SLEEP_SEC)

print(f"\ndone. cost this run: ${total_cost:.4f}")
if LIMIT:
    print(f"projected for 200: ~${total_cost / len(todo) * 200:.2f}")