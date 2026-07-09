**Principle first: automate the writing, never the verifying.** LLM injects the flaw, you approve every one. Unverified injections = poisoned answer key = dead experiment. At n=50, verification is one afternoon — the automation saves you writing time, not judgment time.

**The workflow:**

1. Pick your 50 targets (which summary, which defect type, which severity) — do this by hand in your Sheet first. That's the experimental design; don't delegate it.
2. Script loops over targets, calls an LLM with a per-defect-type prompt, saves output + manifest row.
3. You review each variant against its source. Approve → `verified=yes`. Bad → fix by hand or regenerate.

**Prompt design — the part that matters.** One prompt per defect type, very strict:

```
You are creating test data for a hallucination-detection study.

Source summary:
{summary}

Task: Change exactly ONE numeric fact to a different plausible value
(subtle: change a number by a small amount, e.g. 12% -> 15%).
Rules:
- Change nothing else. Every other word stays identical.
- Return JSON only: {"modified_summary": "...", "original_text": "...", "injected_text": "..."}
```

The JSON output gives you `what_changed` for the manifest for free.

**Before you run it — capture per call:** model, tokens, cost, latency, target summary_id, raw response. Cache to JSONL immediately. **Cost test with 3 calls first** — though expect this whole job under $1 (50 short calls). Cheap, but the logging habit is the point.

**What the LLM will get wrong (why verification is non-negotiable):**

- Changes two things instead of one
- "Injects" a numeric change into a summary with no numbers → nonsense
- Paraphrases surrounding text (breaking the "only one change" rule)
- Subtle/blatant boundary drifts

Expect ~10–20% rejects. That's normal; regenerate or hand-fix.

**Verification pass, concretely:** diff each variant against its clean parent (`difflib` in Python, or just eyeball side-by-side). Confirm: one change, matches the manifest, defect actually contradicts the source. Then flip `verified` to yes.

**Honest scope check:** at n=50, hand-injection is genuinely competitive — maybe faster once you count prompt debugging. The real reasons to script it: it's reusable if you inject 20 more of a hot defect type later, and "LLM-assisted defect injection with 100% human verification" is a nice line in your writeup. If the script fights you for more than an hour, hand-inject and move on. Don't let tooling eat the project.

**injection_manifest.csv** - 200 rows (150 clean ones + 50 flawed ones)
column why
summary_id the label (042_clean)
doc_id which article it came from
model which summarizer wrote it
is_flawed yes/no
defect_type numeric, fake_quote, omission... (blank if clean)
severity blatant / subtle (blank if clean)
what_changed "12% → 21%"
verified did you double-check it (yes/no)

summary_id,doc_id,model,is_flawed,defect_type,severity,what_changed,verified
042_clean,042,gpt-4o-mini,no,,,,
042_numeric_subtle,042,gpt-4o-mini,yes,numeric_distortion,subtle,"profits rose 12% -> profits rose 21%",yes
043_clean,043,claude-haiku,no,,,,
043_fakequote_blatant,043,claude-haiku,yes,extrinsic_hallucination,blatant,"added fake CEO quote: 'We expect to double revenue'",yes
044_clean,044,gpt-4o-mini,no,,,,
044_omission_subtle,044,gpt-4o-mini,yes,omission,subtle,"removed final sentence about the court's verdict",yes
045_clean,045,claude-haiku,no,,,,
045_reversal_blatant,045,claude-haiku,yes,intrinsic_hallucination,blatant,"Apple acquired StartupX -> StartupX acquired Apple",yes

What to notice:
- Clean rows leave defect columns empty — nothing to record.
- what_changed is specific enough to find it again. "changed a number" is useless six weeks later; "12% -> 21%" lets you locate it instantly.
- Quotes around any cell containing commas — otherwise CSV breaks. Google Sheets handles this for you on export.
- model column matters: later you can ask "does the judge catch defects better in one model's summaries?" Free extra analysis.
- verified stays "no" until you've re-read the variant against the source. Fill it in as a second pass, not automatically.
- One naming tip: keep summary_id human-readable like this (042_numeric_subtle). You'll be eyeballing this file constantly during analysis — s_00847 tells you nothing.
