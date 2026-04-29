# Job Scraper & Scorer

A command-line pipeline that scrapes job postings from LinkedIn and Indeed, scores each posting against your career profile using Claude Code VSCODE extension, and generates tailored LaTeX CVs.

## Pipeline Overview

| Phase | Script | Input | Output |
|---|---|---|---|
| 1 — Scrape | `main.py` | `config/config.json` | `data/jobs_cleaned.csv` |
| 2 — Score | `/score-jobs` (Claude Code) | `data/jobs_cleaned.csv` + `config/scoring_profile.md` | `data/analyzed_jobs.csv`, `data/top_matches.csv` |
| 3 — Generate CVs | Manual (Claude) | `master_career_document.md` | `output/*.tex` |
| 4 — Compile PDFs | `compile_cvs.py` | `output/*.tex` | `output/*.pdf` |

## Requirements

```bash
pip install jobspy pandas
sudo apt install texlive-latex-extra   # for PDF compilation
```

Claude Code (VS Code extension or [claude.ai/code](https://claude.ai/code)) is required for Phase 2 scoring.

## Setup

### 1 — Clone and install dependencies

```bash
git clone <repo-url>
cd JobScrapper
pip install jobspy pandas
```

### 2 — Create your configuration

```bash
cp config/config.example.json config/config.json
```

Edit `config/config.json` with your job search terms, location, and filters.

### 3 — Create your scoring profile

```bash
cp config/scoring_profile.example.md config/scoring_profile.md
```

Edit `config/scoring_profile.md` to reflect your actual skills, target roles, and hard caps for stacks/domains you cannot match. This file drives the entire scoring step.

### 4 — Create your career document (optional, for CV generation)

```bash
cp master_career_document_template.md master_career_document.md
```

Fill in your full career history. This is only used during manual CV generation (Phase 3) and is gitignored.

## Usage

### Phase 1 — Scrape

```bash
python main.py
```

Reads `config/config.json`, scrapes LinkedIn and Indeed, and writes:
- `data/jobs.csv` — full scraped dataset
- `data/jobs_cleaned.csv` — slim version (id, url, title, level, function, description, date)

### Phase 2 — Score

Open Claude Code (VS Code extension or claude.ai/code) in this directory and run:

```
/score-jobs
```

This slash command:
1. Runs `python analyze_jobs.py prepare` — bundles the scoring profile + job descriptions into `data/prompts/score_request.md`
2. Claude reads and scores every job in one pass per the rubric in `config/scoring_profile.md`
3. Runs `python analyze_jobs.py ingest data/prompts/scores.json` — joins scores back and writes results

**Manual breakdown** (if you need to run steps individually):

```bash
# Build the scoring prompt
python analyze_jobs.py prepare

# (Claude Code reads data/prompts/score_request.md and writes data/prompts/scores.json)

# Ingest the scores
python analyze_jobs.py ingest data/prompts/scores.json
```

Output:
- `data/analyzed_jobs.csv` — all jobs ranked by `match_score` (1-10)
- `data/top_matches.csv` — filtered to `match_score >= 6`

### Phase 3 — Generate CVs

Use Claude with `master_career_document.md` as context to generate tailored CVs for the top matches. Save `.tex` files to `output/`.

### Phase 4 — Compile PDFs

```bash
# Compile all CVs in output/
python compile_cvs.py

# Compile a single file
python compile_cvs.py output/cv_senior_data_engineer.tex

# Keep auxiliary files (.aux, .log, .out)
python compile_cvs.py --no-clean
```

## Project Structure

```
├── main.py                          # Phase 1: scraper
├── analyze_jobs.py                  # Phase 2: prepare / ingest CLI
├── compile_cvs.py                   # Phase 4: pdflatex wrapper
│
├── config/
│   ├── config.example.json          # search settings template  ← copy → config.json
│   └── scoring_profile.example.md  # scoring rubric template   ← copy → scoring_profile.md
│
├── data/                            # gitignored — all generated outputs
│   ├── jobs.csv
│   ├── jobs_cleaned.csv
│   ├── analyzed_jobs.csv
│   ├── top_matches.csv
│   ├── scores.json
│   └── prompts/                     # intermediate scoring prompt files
│
├── output/                          # gitignored — compiled CVs (.tex / .pdf)
│
├── legacy/
│   └── job_matcher.py               # legacy rule-based scorer (reference only)
│
├── master_career_document_template.md  # career document structure reference
└── .claude/commands/score-jobs.md      # slash command definition
```

## Scoring Profile

`config/scoring_profile.md` The main file,it defines:

- **`role_targets`** — job titles that are a strong fit (with weights)
- **`anti_roles`** — wrong-domain roles with score caps (manufacturing, sales, embedded, etc.)
- **`stack_hard_caps`** — primary stacks you cannot credibly match (Java, .NET, Rust, etc.)
- **`eligibility_hard_fails`** — structural blockers (clearance required, citizenship restrictions)
- **`skills_have`** — your actual skills with proficiency ratings (1-5)
- **`skills_lack`** — gaps to flag as `missing_skills` in the output
- **`bonus_keywords`** — direct stack-twin signals that boost the score (+1 or +2)
- **`scoring_rubric`** — anchored 1-10 scale with explicit anchor descriptions

See `config/scoring_profile.example.md` for the full structure.

## Output Schema

Each job in `data/analyzed_jobs.csv` includes:

| Column | Description |
|---|---|
| `match_score` | Integer 1-10 |
| `matching_skills` | Comma-separated skills found in the JD |
| `missing_skills` | Comma-separated skills required but not held |
| `match_rationale` | 2-3 sentence justification referencing specific JD details |
| `cv_tip` | One-sentence CV tailoring recommendation |
| `cap_reason` | Rule that capped the score, or empty |
| `recommended_cv` | Best-fit CV stem for top-20 jobs, or empty |
