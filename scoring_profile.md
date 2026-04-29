# Scoring Profile — Diego Andres Beltran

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
- `data_analyst` (Power BI heavy) — weight 0.7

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
- `eligibility_restricted` (e.g., First Nations/Inuit/Métis-only postings, or
  citizenship-restricted programs the candidate does not qualify for) → cap 2

## stack_hard_caps

If the role's primary stack is one of these, cap the score regardless of
secondary overlap. The candidate has minimal experience here and would not be
a credible senior hire.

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

Hard structural blockers. Cap at 3 and write the reason into `cap_reason` so
the candidate can audit.

- `security_clearance|reliability_status|government_clearance_required`
- `US_citizen_only|Canadian_citizen_only` (when not "PR/citizen")
- `100%_onsite_outside_metro_vancouver` (e.g., Surrey, Burnaby, Richmond OK;
  Toronto, Montreal, Kelowna, Calgary onsite-only → cap 3 unless remote)
- `posting_restricted_to_designated_group` (and the candidate is not in that
  group)
- `requires_PMP|requires_CTA|requires_PhD` as a hard prerequisite

## skills_have

Skills the candidate can credibly claim at the proficiency shown (1-5, 5 =
deep production experience over multiple projects). Any of these appearing in
a job description is a `matching_skill`.

```
python: 5
sql: 5
pyspark: 5
databricks: 5
azure: 5
azure_data_factory: 5
adf: 5
microsoft_fabric: 5
azure_synapse: 4
azure_ml: 4
azure_devops: 4
azure_openai: 4
azure_ai_foundry: 4
azure_event_hubs: 3
azure_stream_analytics: 3
azure_key_vault: 3
aws: 5
aws_glue: 5
aws_lambda: 4
aws_dms: 4
gcp: 4
bigquery: 4
dataform: 3
unity_catalog: 5
delta_lake: 5
lakehouse: 5
medallion_architecture: 5
power_bi: 4
dax: 4
power_query: 4
power_platform: 3
dataverse: 4
postgresql: 5
sql_server: 5
mongodb: 2
kafka: 3
spark: 5
etl: 5
elt: 5
data_pipeline: 5
data_warehouse: 5
data_lake: 5
terraform: 4
cloudformation: 4
github_actions: 4
jenkins: 3
docker: 3
web_scraping: 4
scikit_learn: 3
gpt-4_integration: 4
prompt_engineering: 3
latex: 5
```

## skills_lack

Skills the candidate has minimal/no experience with. These should be listed
as `missing_skills` when present in a JD — but they are NOT disqualifying
unless the JD treats them as primary requirements (in which case escalate
into `stack_hard_caps` reasoning).

- snowflake
- dbt
- airflow
- prefect / dagster
- kubernetes (production ops)
- helm
- istio / service-mesh
- tableau
- looker
- qlik
- java (as primary)
- scala (as primary)
- go (deep)
- rust
- redis (production)
- elasticsearch / opensearch
- flink (production; only academic exposure)
- iceberg / hudi
- confluent kafka cluster ops

## bonus_keywords

Direct stack-twin signals. When present in a JD, add 1 (light) or 2 (strong)
to the score *after* applying any caps. Stop at 10.

Strong (+2):
- `microsoft_fabric` + `dataflow_gen2`
- `azure_data_factory` + `synapse`
- `unity_catalog`
- `databricks` + `delta_lake`
- `medallion_architecture`
- `azure_ai_foundry` + `gpt-4`
- `power_bi_directlake`

Light (+1):
- `lakehouse`
- `azure_devops`
- `terraform` + `azure`
- `pyspark` + `databricks`
- `bigquery` + `dataform`
- `azure_ml`
- `event_hubs` / `stream_analytics`
- `kafka` + `databricks`

## scoring_rubric

Anchored 1-10 scale. Apply in this order:

1. Check `eligibility_hard_fails` first. If matched → score 1-3 with
   `cap_reason` set. Stop.
2. Check `anti_roles`. If matched → cap accordingly.
3. Check `stack_hard_caps`. If the role's *primary* stack is hard-capped → cap
   accordingly.
4. Score the remaining fit per the anchors below.
5. Apply `bonus_keywords` after the cap step. Cap at 10.

Anchors:

- **10** — direct stack twin: senior data engineer / architect role on
  Azure + (Fabric or Databricks) + (ADF or ELT) + (Power BI optional). The JD
  reads like Diego's recent consulting work. Multi-cloud and consulting tone
  are bonuses.
- **8-9** — strong DE / AE / data-platform / data-architect role on a
  modern data stack with ≥3 of the candidate's core skills as primary
  requirements. Some stack difference (e.g., Snowflake instead of Fabric) is
  acceptable here but should appear in `missing_skills`.
- **6-7** — adjacent: data scientist / ML engineer / senior data analyst /
  BI engineer / DevOps with strong data-platform overlap. Senior DE roles
  with one significant gap (e.g., dbt-heavy or Snowflake-heavy) also live
  here.
- **4-5** — generic Python/cloud overlap, no clear data-platform fit.
  Software-engineering roles where the candidate's data background is
  tangential. AI roles that are agent/product engineering rather than data.
- **1-3** — capped by anti-role, stack hard cap, eligibility, or genuine
  domain mismatch. Manufacturing, sales, embedded, pure QA, intern, etc.

## output_schema

Every job MUST be returned as one JSON object with exactly these fields, in
the same order as the input list:

```json
{
  "match_score": 7,
  "matching_skills": ["Azure", "Databricks", "PySpark"],
  "missing_skills": ["Snowflake", "dbt"],
  "match_rationale": "Two-to-three sentence justification grounded in the JD. Reference specific tooling matches and gaps.",
  "cv_tip": "One sentence with the most important angle to emphasize on the tailored CV for this specific role.",
  "cap_reason": null,
  "recommended_cv": null
}
```

- `match_score` — integer 1-10.
- `matching_skills` / `missing_skills` — arrays of short strings; max ~6 each.
- `match_rationale` — 2-3 sentences; reference concrete JD details, not the
  rubric itself.
- `cv_tip` — actionable, role-specific. Avoid generic advice.
- `cap_reason` — string or null. If a cap was applied, name the rule (e.g.,
  `"stack_hard_caps: .NET"`, `"anti_roles: manufacturing"`,
  `"eligibility_hard_fails: security_clearance"`).
- `recommended_cv` — populated only for the top-20 jobs by `match_score` in
  the Phase-2 section. Otherwise null.
