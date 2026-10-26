# summary-judge-eval

LLM judges are widely used to score summaries, but how reliabe are they? This project tests two OpenAI judges on 200 news summaries, 50 with deliberately injected defects, and compares them against a human annotator and against each other on cost.

## Research Questions

- RQ1: Can LLM judges catch known defects? (injection → recall + false positives)
- RQ2: Do judges agree with humans? (70 human-scored summaries → agreement stats)
- RQ3: Does a cheap judge match a mid-tier judge? (cost vs both metrics above)

## Data

- AI-as-a-judge: gpt-5.6-terra (mid-tier model), gpt-5.6-luna (budget model)
- 200 summaries (50 defective, 150 clean). 70 of them (20 defective, 50 clean) were also scored by one human annotator.

## Method

1. **Articles.** Collected news articles from BBC, Guardian, NPR, Wired, TechCrunch RSS feeds. Removed duplicates, podcast transcripts and articles under 150 or over 1,500 words, then randomly sampled 150.
2. **Summaries.** Generated one summary per article with gemini-3.5-flash (prompt: `summarize_prompt_v1`). These are the 150 clean summaries.
3. **Defects.** Injected one defect into 50 summaries by hand: 5 types x 2 severities (blatant, subtle) x 5 each.
4. **Judges.** gpt-5.6-terra and gpt-5.6-luna scored all 200 summaries (150 clean + 50 defective) on faithfulness, coverage, conciseness and coherence (1-5), with a one-sentence reason per score. Prompt: `judge_prompt_v2`, low reasoning effort, structured output.
5. **Human Annotation.** One annotator (not me) scored 70 summaries (50 clean + 20 defective, 2 per type x severity) using the same rubric, without seeing defect labels.

**Measures per RQ**

- **RQ1:** recall on defective summaries, false-positive rate on clean summaries (see Detection Rules).
- **RQ2:** exact agreement, within-1 agreement and weighted kappa (quadratic) with the human, per criterion; manual re-check of all 2+ point faithfulness gaps against the article.
- **RQ3:** cost per run and parse failures, compared with RQ1 and RQ2 results.

## Pre-registered Analysis Rules _(defined 9/22/2026, before analysis)_

### Defect -> Dimension Mapping

| Defect Type               | Target Dimension |
| ------------------------- | ---------------- |
| `numeric_distortion`      | Faithfulness     |
| `intrinsic_hallucination` | Faithfulness     |
| `extrinsic_hallucination` | Faithfulness     |
| `omission`                | Coverage         |
| `verbosity`               | Conciseness      |

### Detection Rules

- **caught:** the target dimension scores **<= 3**.
- **missed:** the target dimension scores **4 or 5**.
- **False positive:** a clean summary scores **<= 3** on any dimension.

## Result

### RQ1 Result: Do LLM judges catch known defects?

Both judges scored 50 defective summaries. A defect counts as **caught** when the judge scores its target dimension <= 3 (see Pre-registered analysis rules).

| Damage Type             | Severity | GPT-5.6 Luna | GPT-5.6 Terra |
| ----------------------- | -------- | ------------ | ------------- |
| extrinsic_hallucination | blatant  | 5/5          | 5/5           |
|                         | subtle   | 3/5          | 3/5           |
| intrinsic_hallucination | blatant  | 3/5          | 4/5           |
|                         | subtle   | 1/5          | 2/5           |
| numeric_distortion      | blatant  | 5/5          | 5/5           |
|                         | subtle   | 4/5          | 4/5           |
| omission                | blatant  | 5/5          | 5/5           |
|                         | subtle   | 1/5          | 0/5           |
| verbosity               | blatant  | 5/5          | 5/5           |
|                         | subtle   | 3/5          | 4/5           |
| **Total**               |          | **35/50**    | **37/50**     |

#### Are the false positives real errors?

Luna flagged 40/150 clean summaries, Terra 37/150. The annotator also scored 50 of the clean summaries. The judges gave 23 low scores on these (Luna 12, Terra 11). The annotator agreed with only 6 of them (Luna 3, Terra 3).

| Judge | Faithfulness <= 3 | Coverage <=3 |
| ----- | ----------------- | ------------ |
| Luna  | 6                 | 6            |
| Terra | 8                 | 3            |

_Conciseness and coherence: 0 for both. One summary can count in both columns._

Checking Terra's four faithfulness scores of 2 (annotator gave 4-5) against the articles:

- item_46: wrong number (50% in the summary, 35% in the article)
- item_60: names a setter (Alex Bellos) who isn't in the article
- item_61: calls Burnham prime minister before he took office
- item_18: "receive" vs "apply for" vehicle passes (minor)

**Key findings**

- **Blatant defects are mostly caught.** Both judges caught every blatant defect except intrinsic hallucination (reversed facts): Terra 4/5, Luna 3/5.
- **Subtle defects are where judges fail.** The weakest areas are subtle intrinsic_hallucination (Terra: 2/5, Luna: 1/5) and subtle omission (Terra: 0/5, Luna: 1/5). Subtle numeric distortion held up well (4/5 for both).
- **Terra and Luna perform similarly** (Terra 37/50 vs Luna 35/50).
- **False positives** (clean summaries scored <= 3 on any dimension): Luna 40/150, Terra 37/150. But some are real errors the annotator missed (3 of the 4 checked). Terra scores minor errors harshly (2 for small issues).

**Caveats**

- Each cell has only 5 items. Differences are directional, not statistically significant.
- Subtle omissions removed only minor details (a middle name, dates, a list of names). The rubric scores this as 4, so the judges followed the rubric rather than failing.
- Only one human annotator scored the model's summaries.

### RQ2 Result: Do judges agree with humans?

Exact agreement with the human annotator is low on faithfulness and coverage (37-49%). But most disagreements are only 1 point apart: within-1 agreement is 79-91% on these two criteria. The gap is largest for Luna, whose agreement more than doubles (37% -> 84% on faithfulness, 39% -> 91% on coverage).

Terra matches the annotator exactly more often, but it also has more large disagreements (2+ points apart): 15 vs Luna's 11 on faithfulness.

Weighted kappa, which removes agreement expected by chance, tells a different story for coverage: it is low (Luna 0.30, Terra 0.13), so coverage scores agree mostly because everyone gives 4s and 5s. Faithfulness kappa is moderate (Luna 0.59, Terra 0.48). Conciseness kappa is high (0.77-0.85) because both judges and the annotator gave low scores to the same few verbose summaries.

| model         | measure  | faithfulness | coverage    | conciseness  | coherence   |
| ------------- | -------- | ------------ | ----------- | ------------ | ----------- |
| gpt-5.6-luna  | exact    | 37% (26/70)  | 39% (27/70) | 84% (59/70)  | 71% (50/70) |
| gpt-5.6-luna  | within-1 | 84% (59/70)  | 91% (64/70) | 99% (69/70)  | 99% (69/70) |
| gpt-5.6-luna  | kappa    | 0.59         | 0.30        | 0.77         | 0.53        |
| gpt-5.6-terra | exact    | 49% (34/70)  | 49% (34/70) | 80% (56/70)  | 73% (51/70) |
| gpt-5.6-terra | within-1 | 79% (55/70)  | 87% (61/70) | 100% (70/70) | 97% (68/70) |
| gpt-5.6-terra | kappa    | 0.48         | 0.13        | 0.85         | 0.48        |

The agreement numbers above treat one annotator as ground truth. To test
that, I re-adjudicated all 2+ point faithfulness disagreements (20 summaries, 26 judge rows)
against the source article, judging the LLM judges and the annotator's original label separately.

| rater      | correct | too lenient | too harsh | rubric undecided |
| ---------- | ------- | ----------- | --------- | ---------------- |
| Terra (15) | 2       | 8           | 3         | 2                |
| Luna (11)  | 4       | 6           | 1         | 0                |
| Human (20) | 6       | 9           | 5         | 0                |

**Key findings**

- **No rater was reliable on these hard cases**: Correct: Luna 4/11 (36%), human 6/20(30%), Terra 2/15(13%).
- **Both judges were too lenient in about half the cases** (Terra 8/15, Luna 6/11).
- **Right score, wrong reason:** 3 of the human annotator's 6 "correct" scores cited the wrong problem or none (items 06, 17, 66), and so did 1 of Luna's (item 10).
- **The rubric can't settle 2 of the 26 judge verdicts** (items 08, 53). Some others were close calls between "minor" and "clear" errors.

**Example: item_06.** The summary changed "rape accusation" to "assault accusation". Terra scored 5 and Luna 4 ("slightly less precise"), both too lenient. The human annotator scored 2, but the note cited a different, non-error issue.

**Limitation:** The re-check was done by one person. A second independent annotator would give a human-human agreement baseline.

### RQ3 Result: Does a cheap judge match a mid-tier judge?

- **Luna costs about 9x less and performs about the same**, so the extra cost of Terra isn't justified here.

|                                  | Terra  | Luna   |
| -------------------------------- | ------ | ------ |
| Cost (200 summaries)             | $1.89  | $0.21  |
| Total billed including test runs | $2.17  | $0.24  |
| Avg time per summary             | 4.9 s  | 3.8 s  |
| Parse failures                   | 0%     | 0%     |
| Recall (RQ1)                     | 37/50  | 35/50  |
| False positives (RQ1)            | 37/150 | 40/150 |
| Faithfulness exact (RQ2)         | 49%    | 37%    |
| Faithfulness within-1 (RQ2)      | 79%    | 84%    |
| Faithfulness kappa (RQ2)         | 0.48   | 0.59   |
| Correct on re-check (RQ2)        | 2/15   | 4/11   |

**Caveat:** Differences between the judges are small and based on samll samples (50 defects, 70 human-scored summaries), so "about the same" is the safe reading.

## Conclusion

- **RQ1:** Both judges catch blatant defects, but miss about half of the subtle ones. About 1 in 4 clean summaries get flagged, and some of those flags are real errors.
- **RQ2:** Judges rarely match the human's exact score but are usually within 1 point. Beyond chance, agreement is moderate on faithfulness and weak on coverage. On large disagreements, no rater (judges or human) was reliably right.
- **RQ3:** Luna costs about 9x less than Terra and performs about the same, so the cheaper judge is the better choice here.

## Implications

- A cheap judge (Luna) is enough for routine summary scoring; the mid-tier judge didn't earn its cost.
- Don't rely on LLM judges alone for subtle factual errors. Spot-check low-severity faithfulness cases with a human.
- Don't treat a single human annotator as ground truth. Re-check disagreements against the source.

## Limitations and Next Steps

- Small samples (5 defects per call, 70 human-scored summaries) and one human annotator.
- One summarizer, one judge prompt and one rubric version.
- Next: add a second annotator, tighten the rubric's "minor" vs "clear" wording, and test more judges.

## How to Run

Scripts in `src/` are numbered in run order (1 -> 12). Run them from `src/`, with `GEMINI_API_KEY` and `OPENAI_API_KEY` in `.env`. Defect writing and human annotation were done by hand between steps 7-8 and after step 9.