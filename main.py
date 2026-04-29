import csv
import json
import time
from pathlib import Path

import pandas as pd
from jobspy import scrape_jobs

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

with open(ROOT / "config" / "config.json", "r") as f:
    config = json.load(f)

search_terms = config["search_terms"]

all_jobs = []
for term in search_terms:
    jobs = scrape_jobs(
        site_name=config["site_name"],
        search_term=term,
        google_search_term=f"{term} jobs near {config['location']} since yesterday",
        location=config["location"],
        results_wanted=config["results_wanted"],
        hours_old=config["hours_old"],
        country_indeed=config["country_indeed"],
        linkedin_fetch_description=True,
    )
    all_jobs.append(jobs)
    print(f"[{term}] Found {len(jobs)} jobs")

    time.sleep(15)  # Sleep to avoid hitting rate limits

combined = pd.concat(all_jobs, ignore_index=True).drop_duplicates(subset=["job_url"])

# Keyword pre-filter: drop jobs with no relevant tech in title or description
KEYWORDS = config["filter_keywords"]
# [
#     "python", "sql", "azure", "databricks", "aws", "gcp", "spark",
#     "data engineer", "etl", "elt", "pipeline", "kafka", "airflow",
#     "dbt", "data warehouse", "bigquery", "snowflake", "terraform",
#     "pyspark", "data architect", "data platform", "analytics engineer",
#     "power bi", "synapse", "fabric",
# ]

def has_keyword(row):
    text = (str(row.get("title", "")) + " " + str(row.get("description", ""))).lower()
    return any(kw in text for kw in KEYWORDS)

combined_desc =combined[
    combined["description"].notna()
    & (combined["description"].str.strip() != "")
].copy()

combined_desc = combined_desc[combined_desc.apply(has_keyword, axis=1)].copy()

print(f"\nTotal unique jobs: {len(combined_desc)}")
combined_desc["date_scraped"] = pd.to_datetime("today").strftime("%Y-%m-%d")

# previous_jobs = pd.read_csv("jobs.csv")

# combined_desc = pd.concat([previous_jobs, combined_desc], ignore_index=True).drop_duplicates(subset=["job_url"])

combined_desc.to_csv(DATA_DIR / "jobs.csv", quoting=csv.QUOTE_NONNUMERIC, escapechar="\\", index=False)

cleaned = combined_desc[["id", "job_url", "title", "job_level", "job_function", "description","date_scraped"]].copy()

cleaned.to_csv(DATA_DIR / "jobs_cleaned.csv", quoting=csv.QUOTE_NONNUMERIC, escapechar="\\", index=False)

