# summary-judge-eval

## Research Questions

RQ1: Can LLM judges catch known defects? (injection → recall + false positives)
RQ2: Do judges agree with humans? (natural summaries → agreement stats)
RQ3: Does a cheap judge match a mid-tier judge? (cost vs both metrics above)

## Data

AI-as-a-judge: gpt-5.6-terra (mid-tier model), gpt-5.6-luna (budget model)

## Pre-registered Analysis Rules _(defined 9/22/2026, before analysis)_

### Defect -> Dimension Mapping

| Defect Type               | Target Dimension |
| ------------------------- | ---------------- |
| `numeric_distortion`      | Faithfulness     |
| `intrinsic_hallucination` | Faithfulness     |
| `extrinsic_hallucination` | Faithfulness     |
| `omission`                | Coverage         |
| `verbosity`               | Conciseness      |

### Defection Rules

- **caught:** the target dimension scores **<= 3**.
- **missed:** the target dimension scores **4 or 5**.
- **False Positive:**: a clean summary scores **<= 3** on any dimension.

## Result

Terra - 0% parse-failure rate with structured outputs. compare this with luna model ( ~$2.17)

Luna - $0.24
