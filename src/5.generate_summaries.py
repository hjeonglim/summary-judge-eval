import os
import json
import time
from google import genai
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime, timezone

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

input_path = "../data/private/eval_dataset.jsonl"
output_path = "../data/model_summary.jsonl"
template = Path("../prompts/summarize_prompt_v1.txt").read_text(encoding="utf-8")


SUMMARY_MODEL = "gemini-3.5-flash"
MINIMAL = "minimal"
STATUS_OK = "ok"
STATUS_EMPTY = "empty"
STATUS_ERROR = "error"

seen = set()
if Path(output_path).exists():
    seen = {json.loads(l)["doc_id"] for l in open(output_path, encoding="utf-8")}

def get_model_response(article):
    prompt = template.replace("{article_text}", article["text"])
    start = time.time()
    generated_at = datetime.now(timezone.utc).isoformat()

    try:
        interaction = client.interactions.create(
            model=SUMMARY_MODEL, 
            input=prompt, 
            generation_config={
                "thinking_level": MINIMAL
            }
        )
    except Exception as e:
        return {
            "doc_id": article["id"],
            "status": STATUS_ERROR,
            "error": str(e),
            "model": SUMMARY_MODEL,
            "generated_at": generated_at,
        }

    summary = interaction.output_text

    if not summary:
        return {
            "doc_id": article["id"],
            "status": STATUS_EMPTY,
            "model": SUMMARY_MODEL,
            "generated_at": generated_at
        }
    
    return {
        "doc_id": article["id"],
        "status": STATUS_OK,
        "summary": summary,
        "summary_word_count": len(summary.split()),
        "model": SUMMARY_MODEL,
        "prompt_version": "summarize_prompt_v1",
        "input_tokens": interaction.usage.total_input_tokens,
        "output_tokens": interaction.usage.total_output_tokens,
        "thought_tokens": interaction.usage.total_thought_tokens,
        "latency_sec": round(time.time() - start, 2),
        "generated_at": generated_at
    }

with open(input_path, "r", encoding="utf-8") as f_in:
    articles = [json.loads(a) for a in f_in]

with open(output_path, "a", encoding="utf-8") as f_out:
    for article in articles:
        try:
            if article["id"] in seen:
                continue
            response = get_model_response(article)
            seen.add(article["id"])            
            f_out.write(json.dumps(response, ensure_ascii=False) + "\n")
            time.sleep(1)   
        except Exception as e:
            print(f"error {e} occurred")
            continue
