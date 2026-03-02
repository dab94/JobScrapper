import csv
import json
import time
import pandas as pd
from jobspy import scrape_jobs

with open("config.json", "r") as f:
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
print(f"\nTotal unique jobs: {len(combined)}")
print(combined.head())
combined.to_csv("jobs.csv", quoting=csv.QUOTE_NONNUMERIC, escapechar="\\", index=False)
