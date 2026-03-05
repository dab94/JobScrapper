import csv
import json
import os
import re
import time

import pandas as pd
import anthropic

# -- Config -------------------------------------------------------------------
with open("config.json") as f:
    config = json.load(f)

api_key = config.get("ANTHROPIC_API_KEY")
if not api_key:
    raise ValueError("ANTHROPIC_API_KEY not found in config.json")

client = anthropic.Anthropic(api_key=api_key)

with open(config["MASTER_CARRER_DOC"], encoding="utf-8") as f:
    career_doc = f.read()

with open("resume.tex", encoding="utf-8") as f:
    resume_tex = f.read()

top_n = config.get("top_n_cv", 5)
MODEL = "claude-opus-4-6"
BATCH_SIZE = 5

# -- Load jobs ----------------------------------------------------------------
jobs_df = pd.read_csv("jobs_cleaned.csv")
jobs_with_desc = jobs_df[
    jobs_df["description"].notna()
    & (jobs_df["description"].str.strip() != "")
].copy()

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
        with client.messages.stream(
            model=MODEL,
            max_tokens=4096,
            thinking={"type": "adaptive"},
            system=SCORE_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        ) as stream:
            response = stream.get_final_message()
        text = next(b.text for b in response.content if b.type == "text")
        text = re.sub(r"^```(?:json)?\s*", "", text.strip())
        text = re.sub(r"\s*```$", "", text).strip()
        results = json.loads(text)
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

# -- Phase 2: Generate tailored CVs for top N ---------------------------------
top_jobs = jobs_scored[jobs_scored["description"].notna()].head(top_n)
os.makedirs("output", exist_ok=True)

CV_SYSTEM = f"""You are an expert resume writer specialising in data engineering roles.

Here is the candidate's complete career profile:

{career_doc}

Here is their current one-page LaTeX resume:

{resume_tex}

When asked to tailor the resume for a job:
1. Keep the exact LaTeX structure, packages, and formatting
2. Reorder or rephrase bullet points to best match the job requirements and keywords
3. Prioritise experience and technologies the job description emphasises
4. Return ONLY the complete modified LaTeX content with no explanations or markdown code fences"""


print(f"\nPhase 2: Generating {top_n} tailored CVs")

for i, (idx, row) in enumerate(top_jobs.iterrows()):
    title = str(row.get("title", "job"))
    company = str(row.get("company", "company"))

    title_slug = re.sub(r"[^a-z0-9]+", "_", title.lower())[:30].strip("_")
    company_slug = re.sub(r"[^a-z0-9]+", "_", company.lower())[:20].strip("_")
    filename = f"output/cv_{company_slug}_{title_slug}.tex"

    print(f"  [{i+1}/{top_n}] {title} @ {company} -> {filename}")

    prompt = (
        f"Tailor the resume for this job:\n\n"
        f"Job Title: {title}\n"
        f"Company: {company}\n"
        f"Match Score: {row.get('match_score', 'N/A')}/10\n"
        f"Key tip: {row.get('cv_tip', '')}\n\n"
        f"Job Description:\n{str(row['description'])[:4000]}\n\n"
        "Return the complete modified LaTeX file."
    )

    try:
        with client.messages.stream(
            model=MODEL,
            max_tokens=8192,
            thinking={"type": "adaptive"},
            system=CV_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        ) as stream:
            response = stream.get_final_message()
        tex_content = next(b.text for b in response.content if b.type == "text").strip()
        tex_content = re.sub(r"^```(?:latex|tex)?\n?", "", tex_content)
        tex_content = re.sub(r"\n?```$", "", tex_content).strip()
        with open(filename, "w", encoding="utf-8") as f:
            f.write(tex_content)
    except Exception as e:
        print(f"    Error: {e}")

    if i < top_n - 1:
        time.sleep(6)

print("\nDone.")
print("  analyzed_jobs.csv - all jobs ranked by match score")
print(f"  output/           - {top_n} tailored LaTeX CVs")
