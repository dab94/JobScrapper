import csv
import json
import os
import re
import time

import pandas as pd
from google import genai
from google.genai import types

# -- Config -------------------------------------------------------------------
with open("config.json") as f:
    config = json.load(f)

api_key = config.get("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY not found in config.json")

client = genai.Client(api_key=api_key)

with open(config["MASTER_CARRER_DOC"], encoding="utf-8") as f:
    career_doc = f.read()

with open("resume.tex", encoding="utf-8") as f:
    resume_tex = f.read()

top_n = config.get("top_n_cv", 5)
MODEL = "gemini-2.5-flash-lite"
BATCH_SIZE = 5

# -- Load jobs ----------------------------------------------------------------
jobs_df = pd.read_csv("jobs.csv")
jobs_with_desc = jobs_df[
    jobs_df["description"].notna()
    & (jobs_df["description"].str.strip() != "")
].copy()

# Keyword pre-filter: drop jobs with no relevant tech in title or description
KEYWORDS = [
    "python", "sql", "azure", "databricks", "aws", "gcp", "spark",
    "data engineer", "etl", "elt", "pipeline", "kafka", "airflow",
    "dbt", "data warehouse", "bigquery", "snowflake", "terraform",
    "pyspark", "data architect", "data platform", "analytics engineer",
    "power bi", "synapse", "fabric",
]

def has_keyword(row):
    text = (str(row.get("title", "")) + " " + str(row.get("description", ""))).lower()
    return any(kw in text for kw in KEYWORDS)

before = len(jobs_with_desc)
jobs_with_desc = jobs_with_desc[jobs_with_desc.apply(has_keyword, axis=1)].copy()
print(f"Loaded {len(jobs_df)} jobs. After keyword filter: {len(jobs_with_desc)} relevant (removed {before - len(jobs_with_desc)})")

# -- Phase 1: Score jobs in batches of BATCH_SIZE -----------------------------
SCORE_SYSTEM = f"""You are a career advisor helping a senior data engineer find the best job matches.
Here is the candidate's complete career profile:

{career_doc}

You will receive a list of jobs. Return a JSON array with one object per job, in the same order.
Each object must have exactly these fields:
- match_score: integer from 1 to 10 (10 = perfect match)
- matching_skills: list of strings - skills the candidate has that match the job
- missing_skills: list of strings - skills the job requires that the candidate lacks
- match_rationale: string - 2-3 sentences explaining the score
- cv_tip: string - specific advice on what to highlight in the CV for this job"""

score_config = types.GenerateContentConfig(
    system_instruction=SCORE_SYSTEM,
    response_mime_type="application/json",
)

rows = list(jobs_with_desc.iterrows())
batches = [rows[i:i + BATCH_SIZE] for i in range(0, len(rows), BATCH_SIZE)]
total_batches = len(batches)

print(f"\nPhase 1: Scoring {len(jobs_with_desc)} jobs in {total_batches} batches of {BATCH_SIZE}")

score_results = []

for b, batch in enumerate(batches):
    print(f"  Batch [{b+1}/{total_batches}]")

    batch_text = ""
    for j, (idx, row) in enumerate(batch):
        batch_text += (
            f"\nJob {j+1}:\n"
            f"Title: {row.get('title', 'N/A')}\n"
            f"Company: {row.get('company', 'N/A')}\n"
            f"Description:\n{str(row['description'])[:1500]}\n"
        )

    prompt = (
        f"Score these {len(batch)} jobs. "
        f"Return a JSON array with exactly {len(batch)} objects in the same order.\n"
        + batch_text
    )

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=score_config,
        )
        results = json.loads(response.text)
        if not isinstance(results, list):
            results = [results]
    except Exception as e:
        print(f"    Error: {e}")
        results = []

    # Pad with error entries if the model returned fewer results than expected
    while len(results) < len(batch):
        results.append({
            "match_score": 0,
            "matching_skills": [],
            "missing_skills": [],
            "match_rationale": "No result returned for this job.",
            "cv_tip": "",
        })

    for (idx, _), result in zip(batch, results):
        result["_idx"] = idx
        score_results.append(result)

    if b < total_batches - 1:
        time.sleep(6)

# -- Merge scores into DataFrame ----------------------------------------------
score_df = pd.DataFrame(score_results).set_index("_idx")

score_df["matching_skills"] = score_df["matching_skills"].apply(
    lambda x: ", ".join(x) if isinstance(x, list) else str(x)
)
score_df["missing_skills"] = score_df["missing_skills"].apply(
    lambda x: ", ".join(x) if isinstance(x, list) else str(x)
)

score_cols = ["match_score", "matching_skills", "missing_skills", "match_rationale", "cv_tip"]
jobs_with_desc = jobs_with_desc.join(score_df[score_cols])

for col in score_cols:
    jobs_df[col] = None
jobs_df.update(jobs_with_desc[score_cols])

jobs_scored = jobs_df.sort_values("match_score", ascending=False, na_position="last")
jobs_scored.dropna(axis='columns', how='all', inplace=True)
jobs_scored.to_csv(
    "analyzed_jobs.csv",
    quoting=csv.QUOTE_NONNUMERIC,
    escapechar="\\",
    index=False,
)

print("\nTop 10 matches:")
top10 = jobs_scored[["title", "company", "match_score"]].head(10)
print(top10.to_string(index=False))
print("\nAll results saved to analyzed_jobs.csv")


