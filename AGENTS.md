# Sanjeev's Job Hunt Agent Kit (Zero-Setup Instructions)

Any AI agent opening or given this folder (`job-hunt-agent-kit`) has everything needed to run Sanjeev's job applications, referral outreach, dated Excel/JSON tracking, and Google Sheets sync **immediately with zero setup**.

## Automatic Context & Assets
- **Profile (Source of Truth):** `sanjeev_personal_profile.md`
- **Guardrails (Rules & Constraints):** `guardrails.md`
- **Screening FAQ & Fabricated/Assumed Details:** `mostly_asked_question.md`
- **Resume PDF:** `Sanjeev Resume - SDE .pdf`
- **Full Runbook / Skill:** `.agents/skills/job-hunt/SKILL.md`
- **Dated Daily Trackers:** `trackers/job_hunt_<YYYY-MM-DD>.json` and `trackers/Job_Hunt_Tracker_<YYYY-MM-DD>.xlsx`
- **Google Sheet Config:** `gsheets_config.json`
- **Zero-Dependency Dated Exporter:** `.agents/skills/job-hunt/scripts/export_excel.py`
- **One-Command Launcher / Installer:** `./run_job_hunt.sh`

## Non-Negotiable Execution Rules
1. Never ask Sanjeev to re-upload his resume or re-enter his profile. Always read `guardrails.md`, `sanjeev_personal_profile.md`, and `mostly_asked_question.md`.
2. **(Apply + Referral Across Sites):** Forget about discovery-only backlogs. Target **20+ fresh (`<= 2 days` old) matching jobs across different sites** (`LinkedIn`, `Naukri`, `HiringCafe`, `YC Work at a Startup`, `Indeed`, `quantmloop.ai`, and company career pages), apply to qualifying roles, and request referrals for this and other jobs.
3. **Strict 2-Day Freshness & Previous-Day-Only Deduplication:** Only target postings **<= 2 days old**. Read **only the previous day's JSON** (plus today's JSON if re-running same day) via `export_excel.py --prev-context` — never read all historical JSON files.
4. **No Status Tracing:** Never trace, poll, or update the post-application status of already-applied jobs.
5. **Inbuilt Resume vs. Upload:** Use LinkedIn/Naukri's **inbuilt/saved resume** on LinkedIn & Naukri applications; attach `Sanjeev Resume - SDE .pdf` on external ATS forms and **always attach it when sending referral messages or emails**.
6. **Referral Template Only :**
   - Use **only** Sanjeev's exact referral template (`Daffodil Software`, preserving line breaks) for **both** Gmail drafts/emails and LinkedIn messages.
   - Never fabricate email addresses or contacts.
   - Do **not** store `message_body` in every outreach row — store only **2 templates** (`gmail_draft` and `linkedin`) at top level / in the `Templates <YYYY-MM-DD>` sheet.
7. **Consistent Screening Answers (`mostly_asked_question.md`):** Consult `mostly_asked_question.md` before filling screening forms. If you must fabricate or assume any detail not explicitly in `sanjeev_personal_profile.md`, append that Q&A pair to `mostly_asked_question.md` immediately.
8. **Dated Trackers & Sync Once:** Create today's dated JSON (`trackers/job_hunt_<YYYY-MM-DD>.json`) and dated Excel (`trackers/Job_Hunt_Tracker_<YYYY-MM-DD>.xlsx`, with dated sheet titles such as `Jobs <YYYY-MM-DD>`) via `.agents/skills/job-hunt/scripts/export_excel.py`, and batch-sync new items to Google Sheets (`gsheets_config.json`) once at the end if `gsheets` is installed.

---

## Copy-Paste Prompt for Any Other Agent
Give any AI agent access to this folder and paste:

> Read `AGENTS.md`, `guardrails.md`, `sanjeev_personal_profile.md`, `mostly_asked_question.md`, and `.agents/skills/job-hunt/SKILL.md` in this directory. Run `python3 .agents/skills/job-hunt/scripts/export_excel.py --prev-context` to check ONLY the previous day's JSON for deduplication. Target 20+ fresh (<= 2 days old) matching .NET/C# Backend & Mid-Level SDE roles across sites (LinkedIn, Naukri, HiringCafe, YC Work at a Startup, Indeed, quantmloop.ai, and company career pages) (apply + referral only, no discovery backlog, no status tracing of applied applications). Apply directly (LinkedIn/Naukri inbuilt resume or `Sanjeev Resume - SDE .pdf` on external ATS), check/update `mostly_asked_question.md` for any screening answers, send referral requests using ONLY the exact referral template (`Daffodil Software`, always attaching `Sanjeev Resume - SDE .pdf`) for Gmail and LinkedIn, save today's dated JSON and dated Excel (storing only 2 message templates — 1 gmail_draft, 1 linkedin — without `message_body` on outreach rows) via `.agents/skills/job-hunt/scripts/export_excel.py`, and batch-sync to Google Sheets once at the end if available.
