# esg_scoring

Streamlit app that asks ESG (Environmental / Social / Governance) compliance questions and computes a weighted score out of 100. Supporting document uploads are optional and increase the score for a "Yes" response.

## What’s in this repo

- `app.py`: Streamlit UI; loads `data/questions.json`, collects responses, and displays the final score.
- `data/questions.json`: Question bank (per dimension) with `id`, `question`, and `weight`.
- `modules/scoring.py`: Score calculation logic.
- `modules/utils.py`: File-upload persistence helpers (writes to `uploads/`).
- `requirements.txt`: Python dependencies.

## Setup & run

1. Create a venv and install deps:
   - `python -m venv .venv`
   - `source .venv/bin/activate`
   - `pip install -r requirements.txt`
2. Start the app:
   - `streamlit run app.py`

## Data contract (`data/questions.json`)

The app expects a JSON object mapping ESG dimensions to lists of question objects:

- Required fields per question:
  - `id` (string): unique across the whole question bank (used as a Streamlit widget key)
  - `question` (string)
  - `weight` (number): used for weighted scoring

Example shape:

```json
{
  "Environmental": [
    { "id": "E1", "question": "…", "weight": 0.15 }
  ],
  "Social": [
    { "id": "S1", "question": "…", "weight": 0.10 }
  ]
}
```

## Scoring logic

For each question:

- If `answer == "No"` → contribution is `0.0 * weight`
- If `answer == "Yes"` and no upload → contribution is `0.7 * weight`
- If `answer == "Yes"` and upload provided → contribution is `1.0 * weight`

The total is normalized to 0–100 by dividing by the sum of weights.

## Bugs / errors / broken logic found (and fixed)

1. **Potential `ZeroDivisionError` in scoring**
   - If the question bank is empty, malformed, or weights sum to 0, `compute_score()` could divide by zero.
   - Fix: guard `total_weight <= 0` and return `0.0` instead.

2. **Unsafe upload filenames**
   - Upload filenames can include path separators or unusual characters (e.g., `../../file`) depending on client and browser behavior.
   - Fix: sanitize filenames and question IDs before writing to disk, and strip any directory components.

3. **Missing error handling for question-bank loading**
   - If `data/questions.json` is missing or invalid JSON, the app would crash.
   - Fix: show a user-friendly Streamlit error and stop execution.

4. **Unused dependency/import**
   - `modules/scoring.py` imported `pandas` but didn’t use it.
   - Fix: remove the unused import.

## Code cleanup performed

- Added type hints and clearer docstrings in `modules/scoring.py`.
- Centralized basic input normalization in scoring (`weight`, `answer`, `uploaded`).
- Improved readability and safety in `modules/utils.py` with filename sanitization helpers.

## Inline comments added

Inline comments were added only where behavior is non-obvious:

- Streamlit widget keys are based on question IDs to keep state stable across reruns (`app.py`).
- Upload evidence semantics (“Yes with evidence” vs “Yes without evidence”) are called out near the uploader (`app.py`).

## Summary of changes (what and why)

- `modules/scoring.py`: prevent divide-by-zero, remove unused import, add type hints/docstring, treat negative weights as 0 to avoid nonsensical results.
- `modules/utils.py`: sanitize filenames/question IDs before writing uploads to disk to prevent path traversal and improve portability.
- `app.py`: robustly handle missing/invalid `questions.json` and validate required fields per question for clearer failures.
- `notes.md`: contains the previous `README.md` content (moved as requested).

---

# Complete Project Documentation

## 1) Project Overview

`esg_scoring` is a lightweight ESG compliance self-assessment app. It presents a structured question bank across Environmental, Social, and Governance dimensions and produces a weighted compliance score (0–100).

Problem it solves:

- Provides a repeatable, structured way for teams to do an initial ESG “pulse check”.
- Produces a single normalized score from multiple weighted questions.
- Allows optional evidence uploads per “Yes” answer to distinguish between asserted compliance vs. supported compliance.

Non-goals / important notes:

- This is not a certified ESG audit tool; it’s a scoring workflow based on your configured questions/weights.
- The score quality depends on the question bank design (coverage + weights).

## 2) Tech Stack

- Language: Python
- App framework / UI: Streamlit
- Data format: JSON question bank (`data/questions.json`)
- Libraries:
  - `streamlit`: UI widgets, file upload, app runtime
  - `pandas`, `numpy`: present in `requirements.txt` (not required by the current code paths, but allowed for future extensions)

## 3) Architecture Overview

High-level flow:

1. `app.py` loads the question bank from `data/questions.json`.
2. For each dimension and question, the app renders:
   - A Yes/No selector
   - An optional file uploader (only when “Yes”)
3. Each answer is appended into an in-memory `responses` list.
4. When the user clicks “Compute ESG Compliance Score”:
   - `modules/scoring.compute_score(responses)` calculates the final 0–100 score
   - The UI displays success/warning/error feedback based on score thresholds

Modules:

- `modules/scoring.py`
  - Owns the scoring rules and normalization (weights → 0–100).
- `modules/utils.py`
  - Owns file persistence for uploads into `uploads/` (with filename sanitization).

Storage:

- Uploaded files are saved locally on disk under `uploads/`.
- No database is used; all answers live in memory per Streamlit session rerun.

## 4) Installation & Setup

Prerequisites:

- Python 3.10+ recommended

Steps:

1. Create and activate a virtual environment:
   - `python3 -m venv .venv`
   - `source .venv/bin/activate`
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Run the app:
   - `streamlit run app.py`
4. Open the local Streamlit URL shown in your terminal (typically `http://localhost:8501`).

## 5) Usage Guide

### Basic usage

1. Launch the app (`streamlit run app.py`).
2. For each ESG dimension (Environmental/Social/Governance):
   - Read each question.
   - Select “Yes” or “No”.
   - If you select “Yes”, optionally upload a supporting document.
3. Click “Compute ESG Compliance Score”.
4. Review:
   - Your numeric score (0–100)
   - The guidance message (excellent / moderate / low)

### Scoring example (conceptual)

If a question has `weight = 0.10`:

- “No” contributes `0.0 * 0.10`
- “Yes” without upload contributes `0.7 * 0.10`
- “Yes” with upload contributes `1.0 * 0.10`

The app sums all contributions and normalizes by total weight to produce a 0–100 score.

### Customizing questions

Edit `data/questions.json` to:

- Add/remove questions
- Adjust weights
- Add new dimensions (any top-level key is treated as a dimension)

Keep these constraints:

- Each question must have `id`, `question`, and `weight`.
- `id` values should be unique across the entire file to avoid Streamlit widget key collisions.

## 6) API Reference (if applicable)

This project does not expose an HTTP API with endpoints. It is a Streamlit UI application.

Internal callable reference:

- `modules.scoring.compute_score(responses)`
  - Input: iterable of mappings shaped like `{'id': str, 'answer': 'Yes'|'No', 'uploaded': bool, 'weight': float}`
  - Output: `float` score from 0–100 (rounded to 2 decimals)

## 7) Environment Variables

No `.env` file or environment variables are required by the current implementation.

Optional ideas (not implemented yet) you might add later:

- `UPLOAD_DIR`: configure where uploads are stored
- `QUESTIONS_PATH`: configure the question bank path

If you want, I can implement these as real environment variables (with sane defaults) and update the code accordingly.

## 8) Contributing Guide

Contributions are welcome. Suggested workflow:

1. Create a feature branch.
2. Make changes with a focused scope.
3. Run basic checks:
   - `python3 -m py_compile app.py modules/scoring.py modules/utils.py`
4. Open a PR describing:
   - What changed
   - Why it changed
   - How to test it

Style guidance:

- Keep Streamlit UI changes readable and consistent with existing widget usage.
- Keep scoring rules centralized in `modules/scoring.py`.
- Add inline comments only where logic is non-obvious.

## 9) License

No license file is currently included in this repository.

If you tell me which license you want (e.g., MIT, Apache-2.0, GPL-3.0), I can add a `LICENSE` file and update this section to match.

---

# Scaling Guide

This section outlines what will break first as usage grows and a pragmatic path to scale from a single-user MVP to a production-grade deployment.

Assumptions for estimates and recommendations:

- Typical usage is interactive form completion (not high-frequency API calls).
- “Users” below means *monthly active users* (MAU) with modest concurrency (peak concurrent sessions are a small fraction of MAU).
- Uploads are small-to-moderate supporting documents.
- Current code stores uploads on local disk and does not persist responses anywhere.

## 1) Current Bottlenecks (what will break first)

1. **Single-process Streamlit runtime**
   - Streamlit apps are typically served by a single Python process per container/VM.
   - Under load, CPU and memory (and Python GIL contention) will become bottlenecks; latency increases and sessions may reset.

2. **Local-disk file uploads**
   - Uploads currently write to `uploads/` on the app’s local filesystem.
   - In multi-instance deployments, files won’t be shared across instances; on restarts you can lose uploads.

3. **No durable storage for responses**
   - Responses are computed in memory and not stored.
   - If you need analytics, audit trails, or user history, you’ll need a database and an explicit data model.

4. **Question bank is a local file**
   - `data/questions.json` is read from the container filesystem.
   - Updating questions requires redeploying unless you move it into a database or remote config store.

5. **Observability and security gaps**
   - No centralized logging, metrics, tracing, authn/authz, rate limits, or virus scanning for uploads.
   - These become critical before “true scale” to protect availability and data.

## 2) Database Scaling (indexing, caching, sharding, read replicas)

Today: no DB is used.

If you introduce persistence, a typical minimal data model is:

- `users` (optional)
- `assessments` (one submission per run)
- `assessment_answers` (one row per question answered)
- `question_bank` (versioned questions + weights)
- `uploads` (metadata; actual file bytes go to object storage)

Scaling techniques once a DB exists:

- **Indexing**
  - Index `assessments.created_at` for time-range queries and dashboards.
  - Index `(assessment_id, question_id)` for retrieval of answers.
  - If you have multi-tenant orgs, add composite indexes like `(org_id, created_at)`.

- **Caching**
  - Cache the current question bank and scoring metadata in Redis to reduce DB reads.
  - Cache computed aggregates (e.g., org-level ESG averages) with short TTLs.

- **Read replicas**
  - Add 1+ read replicas when analytics/reporting reads compete with write traffic.
  - Route reads (dashboards) to replicas; writes (submissions) to primary.

- **Sharding / partitioning**
  - Prefer *partitioning* by time or tenant before true sharding.
  - True sharding is usually unnecessary until very high write volume; it increases operational complexity.

## 3) Backend Scaling (load balancing, horizontal vs vertical scaling)

Even with Streamlit, the scaling patterns are similar to other web backends.

- **Vertical scaling (scale up)**
  - Easiest first step: move to a larger VM/container size.
  - Good early on; limited ceiling and can get expensive.

- **Horizontal scaling (scale out)**
  - Run multiple identical app instances behind a load balancer.
  - Requires removing local-state dependencies:
    - uploads → object storage (S3/GCS/Azure Blob)
    - configs/question bank → DB or remote config
    - sessions/state → avoid relying on local disk; consider server-side session store if needed

- **Load balancing**
  - Put an L7 load balancer in front (ALB / Cloud Load Balancing / Azure Application Gateway).
  - Prefer stateless requests; if you must, use sticky sessions cautiously.

- **Split “UI” vs “API”**
  - For production: keep Streamlit for UI, but move persistence/scoring into a separate API service (FastAPI).
  - Benefits: clearer security boundary, easier scaling, better testability, and more deployment flexibility.

## 4) Frontend Scaling (CDN, lazy loading, SSR/SSG options)

Streamlit is both UI and server-rendered runtime, so “frontend scaling” is less about SSR/SSG and more about delivering assets efficiently.

- **CDN**
  - If you add a separate web frontend (React/Next.js), serve static assets through a CDN (CloudFront/Cloud CDN/Azure CDN).
  - For Streamlit-only deployments, CDN benefits are limited but you still want TLS termination and edge caching where applicable.

- **Lazy loading / payload control**
  - Keep the question bank reasonably sized per page; consider pagination or progressive disclosure if questions become large.
  - Avoid loading large files into memory; stream uploads directly to object storage once you externalize uploads.

- **SSR/SSG**
  - Not applicable to Streamlit itself.
  - If you build a marketing/docs site, use SSG (e.g., Next.js SSG) and host on object storage + CDN.

## 5) Infrastructure (recommended cloud setup)

Below are pragmatic “production-ish” reference architectures. Pick one cloud; all three are viable.

### AWS reference

- Compute: ECS Fargate (or EKS later) running Streamlit container(s)
- Load balancer: ALB
- Object storage for uploads: S3 (with server-side encryption)
- Database (if added): RDS Postgres
- Cache (optional): ElastiCache Redis
- Secrets: AWS Secrets Manager / SSM Parameter Store
- Logging/metrics: CloudWatch + alarms
- CDN (if adding separate frontend): CloudFront

### GCP reference

- Compute: Cloud Run (simplest) or GKE (later)
- Load balancing: Cloud Load Balancing
- Object storage: GCS
- Database: Cloud SQL for Postgres
- Cache: Memorystore (Redis)
- Secrets: Secret Manager
- Observability: Cloud Logging + Cloud Monitoring

### Azure reference

- Compute: Azure Container Apps (or AKS later)
- Load balancing: Azure Application Gateway
- Object storage: Azure Blob Storage
- Database: Azure Database for PostgreSQL
- Cache: Azure Cache for Redis
- Secrets: Key Vault
- Observability: Azure Monitor + Application Insights

Security add-ons (recommended before significant scale):

- Authentication (SSO/OAuth) if this is used by real organizations.
- Virus/malware scanning pipeline for uploads (async scanning + quarantine).
- Rate limiting / WAF rules at the edge.

## 6) Cost Estimate (rough at 1k / 10k / 100k users)

These are order-of-magnitude monthly costs in USD assuming typical interactive usage and modest file storage. Actual costs vary widely by region, concurrency, file sizes, and whether you add a DB + auth + analytics.

### 1k users (MVP / pilot)

- Single small container/VM + basic load balancer: **$25–$150/mo**
- If using managed DB (small Postgres) + object storage: **$75–$250/mo**

### 10k users (early production)

- 2–4 app instances behind a load balancer: **$200–$800/mo**
- Managed Postgres + 1 replica + Redis cache + object storage/CDN: **$500–$2,000/mo**

### 100k users (growth)

- Multiple services (UI + API), autoscaling, stronger observability: **$2,000–$10,000+/mo**
- With heavier analytics workloads, frequent exports, large uploads, or high concurrency: **$10,000–$30,000+/mo**

What drives the bill most:

- DB size + IOPS, analytics queries, and retention
- File storage + bandwidth egress (CDN helps)
- Number of always-on app instances for peak concurrency
- Logging/metrics volume

## 7) Roadmap (MVP → production-grade)

1. **MVP hardening (still single instance)**
   - Add structured logging, error handling, and basic analytics events.
   - Add an explicit config layer (question bank versioning).
   - Decide if you need user accounts.

2. **Make storage cloud-native**
   - Move uploads from local disk → object storage (S3/GCS/Blob).
   - Store metadata (filename, size, question_id, timestamps) in a DB table.

3. **Add persistence and reporting**
   - Add Postgres and persist each assessment + per-question answers.
   - Add basic admin reporting (score distributions, trends).

4. **Split UI and API**
   - Keep Streamlit as UI, add a FastAPI backend for:
     - submission creation
     - question bank management
     - reporting endpoints
   - Benefits: independent scaling, clearer security, better testability.

5. **Scale out**
   - Containerize and run multiple instances with autoscaling.
   - Add a cache (Redis) for question bank + hot aggregates.
   - Add DB read replica(s) if reporting becomes heavy.

6. **Production reliability**
   - Add SSO/OAuth, role-based access, audit logs.
   - Add WAF/rate limiting, upload scanning, backups/restore drills.
   - Add dashboards/alerts (latency, error rate, DB saturation, queue depth).

7. **Optimization phase**
   - Partition large tables (by tenant/time).
   - Precompute aggregates, introduce async jobs for heavy reporting.
   - Consider multi-region only if business requires it.

---

# Similar Apps / Companies (and how to differentiate)

Below are 10 products in ESG reporting / sustainability management / carbon accounting that solve adjacent problems. For each: what they do, tech stack (if publicly known), business model, scale (public signals), what makes them successful, and where `esg_scoring` can carve out a niche.

Note on accuracy:

- Many vendors do **not** publish full internal tech stacks or precise customer counts; where details are not public, this section says so rather than guessing.

## 1) IBM Envizi

- What they do: ESG data management + ESG reporting (“system of record” for ESG data; audit/finance-grade positioning). Source: `https://www.ibm.com/products/envizi`
- Tech stack (public): not publicly disclosed.
- Business model: enterprise B2B SaaS (IBM product suite / enterprise sales).
- Scale (public signals): enterprise customer case studies; IBM acquisition and ongoing product investment. Sources: `https://newsroom.ibm.com/2022-01-11-IBM-Acquires-Envizi-to-Help-Organizations-Accelerate-Sustainability-Initiatives-and-Achieve-Environmental-Goals`, `https://newsroom.ibm.com/2023-07-18-Digital-Realty-Selects-IBM-Sustainability-Software-to-Transform-Data-into-Insights-Across-its-Global-Data-Centers-and-Offices`
- Why they’re successful: strong enterprise integration story, auditable reporting workflows, and “single system of record” positioning.

## 2) Workiva (ESG / connected reporting)

- What they do: connected reporting platform spanning SEC-style reporting workflows and ESG disclosures.
- Tech stack (public): not publicly disclosed (cloud SaaS).
- Business model: B2B SaaS subscriptions.
- Scale (public signals): Workiva reports a global customer base of **over 6,300 organizations** (2024 Annual Report). Source: `https://workiva.gcs-web.com/static-files/42437dbb-296d-45da-9993-cdd2fcbbf640`
- Why they’re successful: trusted reporting workflows, collaboration/controls, and credibility with finance-led reporting teams.

## 3) Persefoni

- What they do: carbon accounting + climate disclosure workflows (enterprise + financial institution positioning).
- Tech stack (public): not publicly disclosed.
- Business model: B2B SaaS (also offers a self-serve SMB product, “Persefoni Pro”).
- Scale (public signals): publicly reported total funding of **$179M** and **6,000+ organic sign-ups** for Persefoni Pro since launch (March 2024). Source: `https://www.lelezard.com/en/news-21760810.html`
- Why they’re successful: disclosure-grade narrative (auditability + rigor) and a clear wedge via self-serve entry product.

## 4) Watershed

- What they do: enterprise sustainability platform for emissions measurement and reporting; emphasizes data depth and partner ecosystem.
- Tech stack (public): not publicly disclosed.
- Business model: enterprise B2B SaaS (often bundled with partner expertise).
- Scale (public signals): TIME profile reports **~300 clients** including large enterprises and claims tracking **~1% of global CO₂ emissions** through its platform. Source: `https://time.com/6979594/watershed/`
- Why they’re successful: strong data moat, enterprise brand-building, and “measure → plan → act” packaging.

## 5) Plan A

- What they do: carbon accounting + decarbonization + ESG reporting, with strong European regulatory emphasis.
- Tech stack (public): not publicly disclosed.
- Business model: B2B SaaS.
- Scale (public signals): publicly reported **$27M** funding round led by Lightspeed (2023). Source: `https://tech.eu/2023/09/19/lightspeed-leads-27m-round-backing-plan-a/`
- Why they’re successful: regulatory alignment (EU-forward) and clear “platform + expertise” value proposition.

## 6) Sweep

- What they do: carbon management + ESG platform; focuses on streamlining sustainability data and compliance with standards/regulations.
- Tech stack (public): not publicly disclosed; Sweep publicly positions itself as an **AWS technology and data partner**. Source: `https://www.sweep.net/`
- Business model: B2B SaaS.
- Scale (public signals): enterprise-market recognition (e.g., market reports and awards cited on its site). Source: `https://www.sweep.net/`
- Why they’re successful: enterprise collaboration workflows, value-chain/supplier engagement, and strong category marketing.

## 7) Normative

- What they do: carbon accounting platform for Scope 1/2/3 measurement, reporting, and reduction planning.
- Tech stack (public): not publicly disclosed; they emphasize depth/quality of emissions-factor data and calculation transparency.
- Business model: B2B SaaS (platform + expert support).
- Scale (public signals): Normative states it is “built on **349,000 emission factors**” and highlights “calculation transparency”. Source: `https://normative.io/platform/`
- Why they’re successful: defensible methodology story (transparent calculations + data depth) and reduction planning tie-in.

## 8) Greenly

- What they do: carbon accounting + ESG reporting suite, positioned for broad adoption (often SMB-to-mid-market, but used more widely).
- Tech stack (public): not publicly disclosed.
- Business model: B2B SaaS (often paired with expert support).
- Scale (public signals): Greenly publicly states **3,500+ clients**. Source: `https://greenly.earth/en-us/info/`
- Why they’re successful: approachable UX for non-experts, faster onboarding, and strong distribution/brand in sustainability space.

## 9) Microsoft Sustainability Manager (Microsoft Cloud for Sustainability)

- What they do: sustainability data management and reporting platform; positioned as an extensible solution within the Microsoft ecosystem.
- Tech stack (public): Microsoft platform stack (documented as part of Microsoft for Sustainability product architecture). Sources: `https://learn.microsoft.com/en-ca/industry/sustainability/sustainability-manager-overview`, `https://learn.microsoft.com/industry/well-architected/sustainability/sustainability-architecture-overview`
- Business model: enterprise SaaS (Microsoft licensing).
- Scale (public signals): distributed via Microsoft’s enterprise footprint (exact customer counts not publicly standardized).
- Why they’re successful: “already on Microsoft” advantage (identity, data, analytics tooling), and a coherent enterprise integration story.

## 10) Salesforce Net Zero Cloud

- What they do: ESG data management and carbon accounting within the Salesforce ecosystem (“built on CRM” positioning).
- Tech stack (public): Salesforce platform; the product is described as “built on the world’s #1 CRM.” Source: `https://www.salesforce.com/en-us/wp-content/uploads/sites/4/documents/industries/net-zero-cloud/net-zero-cloud-datasheet-v14.pdf`
- Business model: enterprise SaaS add-on (Salesforce customers).
- Scale (public signals): leverages Salesforce distribution; exact product-specific scale not consistently published.
- Why they’re successful: ecosystem leverage (Salesforce data + workflows), extensibility, and packaged ESG workflows for existing customers.

## What makes these companies successful (common patterns)

Across the landscape, success tends to come from:

- **Regulatory alignment**: mapping to CSRD/ESRS, SEC-style disclosure expectations, GHG Protocol, etc.
- **Auditability & trust**: traceable numbers, controls, and defensible methodologies.
- **Integrations**: pulling activity data from ERP/finance/procurement/travel/utilities systems.
- **Repeatable workflows**: collaboration, approvals, change tracking, and reporting templates.
- **Distribution**: platform ecosystem leverage (Microsoft/Salesforce) or enterprise sales motion.
- **“From reporting to action”**: helping teams prioritize reductions, not just measure.

## Where `esg_scoring` can carve out a niche

Your project is intentionally small and flexible; it doesn’t need to compete directly with enterprise suites. Strong differentiation angles:

1. **Open-source, self-hosted ESG questionnaire engine**
   - A fast, auditable “assessment runner” that teams can deploy internally without vendor lock-in.

2. **Template-first approach**
   - Provide curated `questions.json` packs by industry and regulation/framework mapping (starter packs).

3. **Privacy-first / on-prem / offline-friendly**
   - For orgs that cannot upload evidence to SaaS tools, local deployments are a feature.

4. **Time-to-value for SMBs**
   - Position as “ESG readiness assessment in 15 minutes” with education and clear next steps.

5. **Composable foundation**
   - Later, add persistence, user accounts, and reporting without bloating the MVP (e.g., optional FastAPI backend + Postgres + S3).

If you share your target market (SMB vs enterprise), region (EU vs US vs global), and whether you must support specific frameworks (CSRD/ESRS, ISSB, GRI), I can tighten this into a more opinionated product positioning and a prioritized roadmap.
