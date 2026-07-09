## "Done right" checklist — the whole project in one glance:
- Pinned dataset, pinned model versions, temp=0 everywhere
- Rubric with written definitions + examples, piloted before scaling
- Human labels on a subset, collected before seeing judge scores
- Every API call logged: model, tokens, cost, latency, timestamp, raw response cached to disk
- Agreement stats (not just "judge seems right")
- Parse-failure rate reported honestly
- README that tells the story: question → method → findings → limitations


## Phase 0 — Scope lock (1 hour, do not skip)

### Write this in your README first:

Question: "How well do LLM judges agree with humans on summary quality, and where do they fail?"
Source docs: 100–150
Summarizer models: 2 (one strong, one weak — the gap creates signal)
Rubric: 4 dimensions max
Human labels: 75–100 summaries (you)
Judge models: 2

Anything beyond this = v2. Scope creep is your known failure mode. The README scope section is your contract.

**Phase 1 — Source data curation (2–3 days)**
Pick one: news articles (CNN/DailyMail subset), arXiv abstracts+intros, or long Reddit posts. Recommendation: news — length is manageable, quality is judgeable without domain expertise.

Sample 100–150 docs. Filter: 300–1,500 words, English, no tables/lists-heavy junk.
This filtering IS data curation — document your rejection criteria and rejection rate. That's resume material, not chores.
Pin it: save the exact doc set with IDs to disk/repo. Never re-sample.

**Phase 2 — Rubric design (2–3 days, the make-or-break phase)**
Four dimensions, 1–5 scale each:

Faithfulness — no claims absent from source (hallucination check)
Coverage — captures the main points
Conciseness — no padding
Coherence — reads as connected prose

For each: write a one-line definition + what a 1, 3, and 5 look like, with a real example. Vague rubric = garbage labels = dead project.
Pilot it: score 5 summaries yourself, twice, a day apart. If your own scores don't match, the rubric is broken. Fix before scaling.
Portfolio vs production: production uses multiple trained annotators + guidelines iteration. You're one person — say so in the writeup, don't hide it.

**Phase 3 — Summary generation (2–3 days)**
Before any call — capture per request: model, prompt, doc ID, tokens in/out, cost, latency, timestamp, raw response. Cache to disk immediately (JSONL, append-mode) so a crash at doc 90 doesn't restart from zero.
Cost test first: run 5 docs through both models, extrapolate. Expect roughly $5–15 total for generation; if your test says otherwise, stop and check. Never launch the full run before this.

Temp=0, one fixed prompt per model, pinned model versions.
Output: ~200–300 summaries (100–150 docs × 2 models).

**Phase 4 — Human labeling (3–4 days, tedious, do it anyway)**

Randomly sample 75–100 summaries, shuffled and blinded (you must not know which model wrote which — model identity biases you).
Score all 4 dimensions per summary using your rubric.
Do it in ≤10-summary sessions; fatigue degrades labels.
Critical ordering: finish human labels before running the judge. If you see judge scores first, you're anchored and your "human baseline" is contaminated.
Log labeling time per summary — real curation-cost data for your writeup.

**Phase 5 — LLM judge (2–3 days)**

Judge prompt = your rubric verbatim + the source doc + summary → structured JSON scores.
Same logging as Phase 3. Cost test with 5 summaries first. Judging is pricier per call (doc + summary in context) — expect $10–25 for two judges over all summaries.
Force JSON output; build a parser with a "couldn't parse" bucket. Report the parse-failure rate — hiding it is the amateur tell.
Run both judges over all summaries (not just the human-labeled subset — you'll want full coverage for model comparison).

Known judge biases to check for later: length bias (longer = higher scores), self-preference (judge favors its own family's outputs), position/verbosity effects.

**Phase 6 — Analysis (4–5 days, this is the actual product)**

Judge-vs-human agreement: per dimension, Spearman correlation + weighted kappa. Judge-vs-judge too.
Disagreement autopsy: pull the 10–15 biggest human/judge gaps. Read them. Categorize why (judge missed a hallucination? length bias? your rubric was ambiguous?). This section gets you hired.
Model comparison: does the strong summarizer actually beat the weak one, per dimension, per rater?
Bias checks: score vs summary length; judge scoring its own model family.

Portfolio vs production: skipping significance testing and multiple human raters — fine at this scale, state it explicitly in limitations.
Phase 7 — Writeup + repo (2–3 days)

README: question → dataset + curation decisions → rubric → method → findings → limitations (single rater, n, two models).
One killer chart: human vs judge scores scatter, per dimension.
Include total cost + total API calls — signals you think operationally.
Clean notebook or scripts, pinned requirements.txt, branch → PR → merge (like your last project).


Timeline: ~3.5–4 weeks. If Phase 2 rubric pilot fails twice, that's normal — budget the extra day, don't skip the pilot.
Total budget: ~$20–45. Both cost tests before both full runs — non-negotiable.
Start with Phase 0 + 1 this week. Want help drafting the rubric definitions when you hit Phase 2?