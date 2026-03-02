import csv
import time
import pandas as pd
from jobspy import scrape_jobs

search_terms = ["data engineer", "analytics engineer", "data pipeline"]

all_jobs = []
for term in search_terms:
    jobs = scrape_jobs(
        site_name=["indeed", "linkedin", "zip_recruiter", "google", "glassdoor"],
        search_term=term,
        google_search_term=f"{term} jobs near Vancouver, BC since yesterday",
        location="Vancouver",
        results_wanted=40,
        hours_old=72,
        country_indeed='Canada',
        linkedin_fetch_description=True,
    )
    all_jobs.append(jobs)
    print(f"[{term}] Found {len(jobs)} jobs")

    time.sleep(15)  # Sleep to avoid hitting rate limits

combined = pd.concat(all_jobs, ignore_index=True).drop_duplicates(subset=["job_url"])
print(f"\nTotal unique jobs: {len(combined)}")
print(combined.head())
combined.to_csv("jobs.csv", quoting=csv.QUOTE_NONNUMERIC, escapechar="\\", index=False)
