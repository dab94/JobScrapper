# Scoring Profile — [Your Name]

> Compact, scorer-only view of the candidate's fit criteria. Canonical
> biographical source remains `master_career_document.md` — update this file
> when the skill set shifts, not for every CV change.

## role_targets

Roles where the candidate is a strong primary fit. Higher weight = bigger
boost when the title or description matches.

- `data_engineer` — weight 1.0
- `senior_data_engineer` — weight 1.0
- `data_architect` — weight 1.0
- `analytics_engineer` — weight 0.9
- `data_platform_engineer` — weight 0.9
- `cloud_data_engineer` — weight 0.9
- `bi_engineer` — weight 0.8
- `ai_engineer` (data-platform flavor) — weight 0.7
- `mlops_engineer` — weight 0.7
- `data_scientist` — weight 0.6
- `data_analyst` — weight 0.5

## anti_roles

Roles that are wrong-domain regardless of overlapping keywords. Apply the
score cap; a job tagged with multiple anti-roles takes the lower cap.

- `manufacturing|hardware|embedded|firmware` → cap 2
- `mechanical|electrical_field|controls_engineer|SCADA|ICSS` → cap 2
- `sales|account_executive|BDR|sales_engineer|pre_sales|solutions_engineer_sales` → cap 1
- `pure_qa|sdet|test_manager|software_in_test` → cap 3
- `accounting|bookkeeping|AP|AR|financial_analyst_FP&A` → cap 2
- `support_engineer|helpdesk|technical_support` → cap 3
- `intern|coop|junior|entry_level|new_grad|training_program` → cap 3
- `houdini|VFX|3D_pipeline|game_pipeline|USD|Solaris|Maya` → cap 2
- `mobile_native_only` (iOS-only / Android-only) → cap 2
- `revenue_operations|sales_ops|marketing_ops` → cap 2
- `clinical_research_coordinator|nursing|pharma_lab` → cap 1
- `eligibility_restricted` → cap 2

## stack_hard_caps

If the role's primary stack is one of these, cap the score regardless of
secondary overlap.

- `Java|Spring|Spring_Boot` (as primary) → cap 3
- `Kotlin|Android_native` (as primary) → cap 2
- `Scala` (as primary production language) → cap 3
- `.NET|C#|F#` → cap 3
- `Elixir|Phoenix|Erlang` → cap 2
- `Go` (as primary, infra/platform) → cap 4
- `Rust` (as primary) → cap 3
- `embedded_C|C++|RTOS|bootloader|ASIC|FPGA` → cap 2
- `Apex|Salesforce_dev|LWC` → cap 3
- `Node.js|TypeScript` (as primary backend) → cap 4
- `IBM_ODM|Maximo|SAP_ABAP|Pega|Appian` → cap 3
- `Ruby|Rails` → cap 3
- `PHP|Laravel|WordPress` → cap 2

> Secondary mentions (e.g., "nice to have: Java microservice familiarity") do
> not trigger the cap. The trigger is when the job's *primary* tech is one of
> the above.

## eligibility_hard_fails

Hard structural blockers. Cap at 3 and write the reason into `cap_reason`.

- `security_clearance|reliability_status|government_clearance_required`
- `US_citizen_only|Canadian_citizen_only` (when not "PR/citizen")
- `100%_onsite_outside_[YOUR_CITY]`
- `posting_restricted_to_designated_group`
- `requires_PMP|requires_CTA|requires_PhD` as a hard prerequisite

## skills_have

Skills the candidate can credibly claim (1-5, 5 = deep production experience).

```
python: 5
sql: 5
# Add your skills here with proficiency ratings 1-5
# example_skill: 4
```

## skills_lack

Skills the candidate has minimal/no experience with. Listed as `missing_skills`
when present in a JD — not disqualifying unless they are the primary requirement.

- snowflake
- dbt
- airflow
# Add skills you lack here

## bonus_keywords

Direct stack-twin signals. Add 1 (light) or 2 (strong) after caps. Stop at 10.

Strong (+2):
- `your_primary_cloud` + `your_primary_tool`

Light (+1):
- `your_secondary_tool`

## scoring_rubric

Anchored 1-10 scale. Apply in this order:

1. Check `eligibility_hard_fails` first. If matched → score 1-3. Stop.
2. Check `anti_roles`. If matched → cap accordingly.
3. Check `stack_hard_caps`. If primary stack is hard-capped → cap accordingly.
4. Score per the anchors below.
5. Apply `bonus_keywords` after the cap step. Cap at 10.

Anchors:

- **10** — direct stack twin: the JD reads like your recent work.
- **8-9** — strong fit role with ≥3 of your core skills as primary requirements.
- **6-7** — adjacent role or senior role with one significant gap.
- **4-5** — generic overlap, no clear primary-stack fit.
- **1-3** — capped by anti-role, stack hard cap, eligibility, or domain mismatch.

## output_schema

```json
{
  "match_score": 7,
  "matching_skills": ["SkillA", "SkillB"],
  "missing_skills": ["SkillX"],
  "match_rationale": "Two-to-three sentence justification.",
  "cv_tip": "One sentence with the most important angle to emphasize.",
  "cap_reason": null,
  "recommended_cv": null
}
```
