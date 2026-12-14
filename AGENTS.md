# Sanjeev's Job Hunt Agent Kit (Zero-Setup Instructions)

Any AI agent opening or given this folder (`job-hunt-agent-kit`) has everything needed to run Sanjeev's job search, portal applications, referral outreach, Excel tracking, and Google Sheets sync **immediately with zero setup**.

## Automatic Context & Assets
- **Profile & Guardrails (Source of Truth):** `sanjeev_personal_profile.md`
- **Resume PDF:** `Sanjeev Resume - SDE .pdf`
- **Full Runbook / Skill:** `.agents/skills/job-hunt/SKILL.md`
- **Cumulative Pipeline & Deduplication:** `master_tracker.json` and `Job_Hunt_Tracker.xlsx`
- **Google Sheet Config:** `gsheets_config.json`
- **Zero-Dependency Excel Exporter:** `.agents/skills/job-hunt/scripts/export_excel.py`
- **One-Command Launcher / Installer:** `./run_job_hunt.sh`

## Non-Negotiable Execution Rules
1. Never ask Sanjeev to re-upload his resume or re-enter his profile.
2. **Inbuilt Resume vs. Upload:** Use LinkedIn/Naukri's **inbuilt/saved resume** on LinkedIn & Naukri applications; attach `Sanjeev Resume - SDE .pdf` on external ATS forms and **always attach it when sending referral messages or emails**.
3. **Referral Template (Preserve Line Breaks):**
   - Current company is **`Daffodil Software`**.
   - Never fabricate email addresses or contacts.
4. **Autonomous Execution:** Do not pause to ask permission before submitting applications or sending referral emails/messages; fill standard form questions with believable values matching `sanjeev_personal_profile.md` (2 YOE, Daffodil Software, Gurugram, immediate joiner, ₹9L–₹25L / 15 LPA expected). Pause only for login walls, 2FA, or CAPTCHAs.
5. **Track & Sync Once:** Deduplicate against `master_tracker.json`, update `master_tracker.json` and `Job_Hunt_Tracker.xlsx` via `.agents/skills/job-hunt/scripts/export_excel.py`, and batch-sync new items to Google Sheets (`gsheets_config.json`) once at the end of the run.

---

## Copy-Paste Prompt for Any Other Agent
Give any AI agent access to this folder and paste:

> Read `AGENTS.md`, `sanjeev_personal_profile.md`, `.agents/skills/job-hunt/SKILL.md`, and `master_tracker.json` in this directory. Execute the full job-hunt workflow now: find fresh matching .NET/C# Backend & Mid-Level SDE roles (LinkedIn, Naukri, HiringCafe, YC Work at a Startup, Indeed, and any public site), apply directly (using LinkedIn/Naukri inbuilt resume or `Sanjeev Resume - SDE .pdf` on external sites, filling standard fields with best judgement without pausing), send referral requests using the exact multi-line template (`Daffodil Software`, always attaching `Sanjeev Resume - SDE .pdf`), update `master_tracker.json` and `Job_Hunt_Tracker.xlsx` via `.agents/skills/job-hunt/scripts/export_excel.py`, and batch-sync to Google Sheets (`gsheets_config.json`) once at the end.
