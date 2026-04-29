"""Prepare a Claude-Code-driven scoring request and ingest the response.

The old version called the Anthropic API directly in batches of 5. This
version splits the flow in two so the scoring step runs on the user's
Claude Code subscription instead:

    python analyze_jobs.py prepare              # bundles jobs + rubric
    /score-jobs   (inside Claude Code)          # produces data/prompts/scores.json
    python analyze_jobs.py ingest data/prompts/scores.json
"""
import argparse
import csv
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
JOBS_CSV = DATA_DIR / "jobs_cleaned.csv"
PROFILE_MD = ROOT / "config" / "scoring_profile.md"
PROMPTS_DIR = DATA_DIR / "prompts"
PROMPT_FILE = PROMPTS_DIR / "score_request.md"
INDEX_FILE = PROMPTS_DIR / "jobs_index.json"
ANALYZED_CSV = DATA_DIR / "analyzed_jobs.csv"
TOP_MATCHES_CSV = DATA_DIR / "top_matches.csv"
SCORES_JSON = DATA_DIR / "scores.json"
OUTPUT_DIR = ROOT / "output"

SCORE_FIELDS = [
    "match_score",
    "matching_skills",
    "missing_skills",
    "match_rationale",
    "cv_tip",
    "cap_reason",
    "recommended_cv",
]
TOP_N_FOR_CV_MATCH = 20


def cmd_prepare() -> None:
    if not JOBS_CSV.exists():
        raise SystemExit(f"{JOBS_CSV} not found — run main.py first.")
    if not PROFILE_MD.exists():
        raise SystemExit(f"{PROFILE_MD} not found.")

    jobs = pd.read_csv(JOBS_CSV)
    profile = PROFILE_MD.read_text(encoding="utf-8")
    cvs = sorted(p.stem for p in OUTPUT_DIR.glob("*.tex")) if OUTPUT_DIR.exists() else []

    PROMPTS_DIR.mkdir(exist_ok=True)

    index = [
        {
            "n": i + 1,
            "id": row["id"],
            "title": row.get("title", ""),
            "job_url": row.get("job_url", ""),
        }
        for i, (_, row) in enumerate(jobs.iterrows())
    ]
    INDEX_FILE.write_text(json.dumps(index, indent=2), encoding="utf-8")

    parts = [
        "# Job Scoring Request",
        "",
        "You are scoring jobs for Diego Andres Beltran, a senior data engineer + MBA candidate based in Vancouver, BC.",
        "Apply the scoring profile below strictly. Read the full rubric first.",
        "",
        "---",
        "",
        profile.strip(),
        "",
        "---",
        "",
        "## Instructions",
        "",
        "1. Score every job below in the order given.",
        "2. For each job, walk the rubric in this order: `eligibility_hard_fails` → `anti_roles` → `stack_hard_caps` → fit anchors → `bonus_keywords` (with the +1/+2 cap rule).",
        "3. When a cap rule applies, set `cap_reason` to the rule name (e.g. `\"stack_hard_caps: .NET\"`, `\"anti_roles: manufacturing\"`).",
        "4. `match_rationale` should reference concrete JD details (tools named, location, seniority signals) — not the rubric itself.",
        "5. `cv_tip` should be one sentence, role-specific.",
        "6. After scoring, take the top "
        + str(TOP_N_FOR_CV_MATCH)
        + " jobs by `match_score` and pick the single best CV from the `available_cvs` list for each. Set `recommended_cv` on those jobs only; leave it `null` everywhere else.",
        "7. Output ONLY a JSON object matching `output_format` below. No commentary, no Markdown fences.",
        "",
        "## available_cvs",
        "",
        json.dumps(cvs, indent=2) if cvs else "[]  (no CVs in output/ yet — leave recommended_cv null for all jobs)",
        "",
        "## output_format",
        "",
        "```json",
        "{",
        '  "scores": [',
        "    { /* one object per job, schema as in scoring_profile.md output_schema */ },",
        "    ...",
        "  ]",
        "}",
        "```",
        "",
        "Save the output to `prompts/scores.json`.",
        "",
        "---",
        "",
        f"## Jobs ({len(jobs)} total)",
        "",
    ]

    for i, (_, row) in enumerate(jobs.iterrows()):
        parts.append(f"### Job {i + 1}")
        parts.append("")
        parts.append(f"- **id**: {row['id']}")
        parts.append(f"- **title**: {row.get('title', '')}")
        parts.append(f"- **job_level**: {row.get('job_level', '') or 'n/a'}")
        parts.append(f"- **job_function**: {row.get('job_function', '') or 'n/a'}")
        parts.append("")
        parts.append("**description**:")
        parts.append("")
        parts.append(str(row.get("description", "")).strip())
        parts.append("")
        parts.append("---")
        parts.append("")

    PROMPT_FILE.write_text("\n".join(parts), encoding="utf-8")

    print(f"Wrote {PROMPT_FILE.relative_to(ROOT)} ({len(jobs)} jobs)")
    print(f"Wrote {INDEX_FILE.relative_to(ROOT)}")
    print(f"\nNext: run /score-jobs in Claude Code, then:")
    print(f"  python analyze_jobs.py ingest data/prompts/scores.json")


def _normalize_list(v) -> str:
    if isinstance(v, list):
        return ", ".join(str(x) for x in v)
    return str(v) if v is not None else ""


def cmd_ingest(scores_path: Path) -> None:
    if not scores_path.exists():
        raise SystemExit(f"{scores_path} not found.")
    if not INDEX_FILE.exists():
        raise SystemExit(f"{INDEX_FILE} not found — run prepare first.")
    if not JOBS_CSV.exists():
        raise SystemExit(f"{JOBS_CSV} not found.")

    payload = json.loads(scores_path.read_text(encoding="utf-8"))
    scores = payload.get("scores") if isinstance(payload, dict) else payload
    if not isinstance(scores, list):
        raise SystemExit("Scores file must be a JSON array or {\"scores\": [...]}.")

    index = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
    if len(scores) != len(index):
        raise SystemExit(
            f"Score count mismatch: index has {len(index)} entries, scores has {len(scores)}."
        )

    required = {"match_score", "matching_skills", "missing_skills", "match_rationale", "cv_tip"}
    for i, s in enumerate(scores):
        missing = required - set(s.keys())
        if missing:
            raise SystemExit(f"Job {i + 1} missing required fields: {sorted(missing)}")
        ms = s["match_score"]
        if not isinstance(ms, int) or not 1 <= ms <= 10:
            raise SystemExit(f"Job {i + 1} match_score must be int 1-10, got {ms!r}")

    jobs_df = pd.read_csv(JOBS_CSV)
    if len(jobs_df) != len(scores):
        raise SystemExit(
            f"jobs_cleaned.csv has {len(jobs_df)} rows but scores has {len(scores)}."
        )

    score_rows = []
    for entry, s in zip(index, scores):
        row = {
            "id": entry["id"],
            "match_score": s["match_score"],
            "matching_skills": _normalize_list(s.get("matching_skills")),
            "missing_skills": _normalize_list(s.get("missing_skills")),
            "match_rationale": s.get("match_rationale", ""),
            "cv_tip": s.get("cv_tip", ""),
            "cap_reason": s.get("cap_reason") or "",
            "recommended_cv": s.get("recommended_cv") or "",
        }
        score_rows.append(row)
    score_df = pd.DataFrame(score_rows).set_index("id")

    merged = jobs_df.set_index("id").join(score_df, how="left").reset_index()
    merged.sort_values("match_score", ascending=False, na_position="last", inplace=True)
    merged.dropna(axis="columns", how="all", inplace=True)

    merged.to_csv(ANALYZED_CSV, quoting=csv.QUOTE_NONNUMERIC, escapechar="\\", index=False)
    top = merged[merged["match_score"] >= 6]
    top.to_csv(TOP_MATCHES_CSV, quoting=csv.QUOTE_NONNUMERIC, escapechar="\\", index=False)

    SCORES_JSON.write_text(json.dumps(scores, indent=2), encoding="utf-8")

    print(f"Wrote {ANALYZED_CSV.name}  ({len(merged)} rows)")
    print(f"Wrote {TOP_MATCHES_CSV.name}  ({len(top)} rows, score >= 6)")
    print(f"Wrote {SCORES_JSON.name}")
    print("\nTop 10:")
    print(merged[["title", "match_score"]].head(10).to_string(index=False))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("prepare", help="Bundle jobs_cleaned.csv + scoring_profile.md into a Claude Code prompt")
    ing = sub.add_parser("ingest", help="Read scores JSON and write analyzed_jobs.csv + top_matches.csv")
    ing.add_argument("scores", type=Path, help="Path to scores JSON produced by /score-jobs")
    args = parser.parse_args()

    if args.cmd == "prepare":
        cmd_prepare()
    elif args.cmd == "ingest":
        cmd_ingest(args.scores)


if __name__ == "__main__":
    main()
