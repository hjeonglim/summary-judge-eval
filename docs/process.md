## Source Fresh Data
The Problem: Standard datasets (like CNN/DailyMail) are baked into LLM training data, meaning the AI might just be remembering the answers.

The Solution: Scrape 150–300 fresh news articles (or use standardized press releases) from the last 30-90 days to guarantee the AI has never seen them.

The Setup: Separate the "Key Points" bullet points (to use as a cheat sheet for human graders) from the main body text (to use as the source material for the AI).

## Generate and Corrupt Summaries
You need to generate candidate summaries using the AI models you are testing, but you cannot only use clean summaries. To test a judge, you must intentionally feed it mistakes.

Generate: Ask your AI to summarize the 150-300 articles.

### Inject Flaws (Perturbation) step by step:
Say Phase 3 gave you a clean summary of doc #042:

- Keep the original untouched. 042_clean stays in your dataset as-is.
- Copy it. Duplicate the text.
- Corrupt the copy — ONE defect only. E.g., the source says "profits rose 12%," your copy now says "profits rose 21%." Everything else identical. 042_numeric_subtle.
    **Contradictions**: Change facts (e.g., Tuesday to Wednesday).
    **Fake Additions**: Add plausible but fake sentences.
    **Omissions**: Delete the main point of the story.
    **Verbosity**: Pad a good summary with fluffy jargon to test if the judge favors long answers.`
- Record it in the manifest immediately (see below).
- Repeat for your ~50–60 planned variants across defect types.

3. Establish the Human "Gold Standard"
Give this mixed, corrupted dataset to human experts.

Crucial: Do not tell them which summaries are flawed.

Have them grade the summaries from 1-5. Give them the "Key Points" cheat sheet so they don't burn out reading full articles.

The resulting human scores are your absolute ground truth.

4. Test the AI Judge
Give the exact same mixed dataset to your LLM Judge.

Crucial: Do not give the judge the "Key Points" cheat sheet. Force it to read the full source article (Reference-Free Evaluation) to test its actual reasoning skills.

Use a Chain-of-Thought prompt (forcing the judge to list facts before scoring) to prevent it from hallucinating a score.

5. Compare the Results
Compare the LLM Judge's scores against the Human's scores.

If the AI Judge catches the injected flaws and outputs the same low scores as the humans, it is validated and can replace them.

If it misses the flaws (especially fake additions) or scores fluffy summaries higher than concise ones, your judge needs prompt-tuning.