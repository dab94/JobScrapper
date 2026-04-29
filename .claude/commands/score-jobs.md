---
description: Score jobs_cleaned.csv against the scoring profile and write analyzed_jobs.csv + top_matches.csv
---

You are running the end-to-end job-scoring flow for this repo. Follow these steps exactly.

## Step 1 — Build the prompt

Run:

```
python analyze_jobs.py prepare
```

This writes `data/prompts/score_request.md` (the rubric + every job from `data/jobs_cleaned.csv`) and `data/prompts/jobs_index.json` (a 1-based index mapping job number → CSV `id`). If this command fails, stop and surface the error to the user.

## Step 2 — Score the jobs

Read `data/prompts/score_request.md` in full. Apply the rubric strictly:

1. Walk each job in order.
2. For each job, check `eligibility_hard_fails` → `anti_roles` → `stack_hard_caps`. If any apply, set `cap_reason` to the rule name and cap `match_score` accordingly.
3. Otherwise, score per the fit anchors in `scoring_rubric`.
4. Apply `bonus_keywords` (+1 light, +2 strong) after the cap step. Cap the final score at 10.
5. Identify the top 20 jobs by `match_score` (ties broken by job order). For those jobs only, set `recommended_cv` to the best-fit stem from the `available_cvs` list embedded in the prompt. For all other jobs, leave `recommended_cv` as `null`.

Build a single JSON object of the form:

```json
{
  "scores": [
    { "match_score": 7, "matching_skills": [...], "missing_skills": [...],
      "match_rationale": "...", "cv_tip": "...", "cap_reason": null,
      "recommended_cv": null },
    ...
  ]
}
```

The array MUST contain exactly one entry per job, in the same order as the prompt. Each entry MUST include all seven fields (`cap_reason` and `recommended_cv` may be `null`).

Write the JSON to `data/prompts/scores.json`. Do not include any prose, code fences, or commentary — the file must be parseable JSON.

## Step 3 — Ingest the scores

Run:

```
python analyze_jobs.py ingest data/prompts/scores.json
```

This validates the schema, joins the scores back to `data/jobs_cleaned.csv`, and writes `data/analyzed_jobs.csv`, `data/top_matches.csv`, and `data/scores.json`. The script will fail loudly if the schema is wrong — fix the JSON and re-run. Surface the printed top-10 summary to the user.

## Notes

- Do not modify `master_career_document.md`, `config/scoring_profile.md`, or `analyze_jobs.py` while running this command.
- If `data/prompts/score_request.md` is large, that is expected — read it once and score in a single pass rather than chunking, so calibration stays consistent across jobs.
- If a job description is ambiguous about its primary stack, prefer the lower score and explain the uncertainty in `match_rationale`.
