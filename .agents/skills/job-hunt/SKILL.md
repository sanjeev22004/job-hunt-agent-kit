---
name: job-hunt
description: >-
  Run Sanjeev's job-hunt workflow on demand: apply and request referrals for 
  fresh jobs(<= 2 days old) .NET/C# Backend and Mid-Level SDE roles, log screening
  answers in mostly_asked_question.md, write dated JSON and Excel trackers
  (storing only 2 templates: 1 gmail_draft, 1 linkedin), and sync to Google
  Sheets.
---

# Job Hunt & Referral Outreach (`/job-hunt`)

Use this skill when the user invokes `/job-hunt` or asks to apply to jobs and send referral messages/emails.

## 1. Load Context Automatically (Never Ask to Re-upload)

Resolve `<SOURCE_DIR>` as the folder containing `sanjeev_personal_profile.md` (default on this machine: `/home/unthinkable-lap/Desktop/job-hunt-agent-kit`).

1. Read `<SOURCE_DIR>/guardrails.md`, `<SOURCE_DIR>/sanjeev_personal_profile.md`, `<SOURCE_DIR>/mostly_asked_question.md`, and `<SOURCE_DIR>/gsheets_config.json`.
2. **Previous-Day-Only Deduplication:**
   Run `--prev-context` so you read **only the previous day's JSON** (and today's JSON if re-running today)—never read all historical JSON files:
   ```bash
   python3 "<SOURCE_DIR>/.agents/skills/job-hunt/scripts/export_excel.py" \
     --prev-context \
     --trackers-dir "<SOURCE_DIR>/trackers"
   ```
3. **Resume Handling:**
   - On **LinkedIn** and **Naukri** job applications, use the **inbuilt/saved resume** already stored in Sanjeev's LinkedIn/Naukri account.
   - On **external portals/ATS forms** requiring a file upload and on **all referral messages/emails**, use `<SOURCE_DIR>/Sanjeev Resume - SDE .pdf`.

### Key Guardrails Summary (Full Rules in `guardrails.md`)
- **No 20-Job Restriction:** Target **20+ fresh matching jobs** across different sites per run (apply to all qualifying roles found).
- **Strict Freshness:** Only postings **<= 2 days old**.
- **No Status Tracing:** Never check, poll, or update post-application status of previously applied jobs.
- **Targeting:** `.NET Developer`, `Backend Engineer (.NET / C#)`, `.NET Full Stack Developer`, `SDE / Mid-Level`, `Backend Engineer` (1–5 YOE, positioned as 2+ YOE), Remote India or India Hybrid/On-site, `₹9L–₹25L+` (`15 LPA` expected), immediate joiner (`0` days), no foreign visa sponsorship. Exclude Intern/Fresher/Manager/Director/VP/QA-only and excluded stacks listed in `guardrails.md`.

## 2. Select & Apply to Fresh Jobs (<= 2 Days Old)

1. Search LinkedIn, Naukri, HiringCafe, YC Work at a Startup, Indeed, `quantmloop.ai` (`https://quantmloop.ai`), and company career pages for qualifying roles posted **<= 2 days ago** whose URLs are not in the previous day's (or today's) JSON (target **20+ fresh matching jobs** across different sites).
2. Apply immediately to each qualifying job via browser (or verified direct email if that is the application method):
   - Use inbuilt resume on LinkedIn Easy Apply / Naukri; upload `Sanjeev Resume - SDE .pdf` on external ATS forms.
   - **Screening Questions (`mostly_asked_question.md`):** Check `mostly_asked_question.md` first and reuse recorded answers. If a form requires a detail not in `sanjeev_personal_profile.md` (and you assume/fabricate a value), **append the Q&A to `mostly_asked_question.md` immediately** so future runs stay consistent.
   - Pause only for login walls, 2FA, or CAPTCHAs.

## 3. Referral Outreach (Use ONLY the Referral Template)


1. Find **publicly listed** contacts (strict rule: **never fabricate email addresses or contact info**):
   - Up to 3 Recruiting Team (Technical Recruiter, Talent Acquisition, Hiring Manager)
   - Up to 3 Engineering Team (Software Engineer Dept)
   - Up to 3 Junior Engineers (ASE / SDE I)
2. **Use ONLY Sanjeev's Referral Template (Preserve Line Breaks)** for **both** Gmail (emails/drafts) and LinkedIn messages—do not invent custom templates:

```text
Hi [Name],

I'm Sanjeev, a Software Development Engineer at Daffodil Software with around 2 years of experience. I came across the [Job Title] opening at [Company] and feel my profile is a good fit. Would you be open to referring me?

Here's the job link: [link]

I'm happy to share my resume or any other details you need. Thanks a lot!

Sanjeev Prasad
sanjeevprasad2004@gmail.com | 7546022671
LinkedIn: https://www.linkedin.com/in/sanjeev2004/
```

3. **Sending / Drafting & Always Attaching Resume:**
   - **Always attach `<SOURCE_DIR>/Sanjeev Resume - SDE .pdf`** on every referral email/draft and on LinkedIn messages/InMail where file attachment is supported.
   - **Gmail (`gmail` CLI):**
     - Unattended scheduled runs (`AGY_UNATTENDED` set): `gmail mutate create-draft --to "<email>" --subject "<subject>" --body-file <file> --file "<SOURCE_DIR>/Sanjeev Resume - SDE .pdf"` (or attach PDF if supported; verify `gmail` CLI flags).
     - Interactive runs: `gmail mutate send-with-attachment --to "<email>" --subject "<subject>" --body-file <file> --attach "<SOURCE_DIR>/Sanjeev Resume - SDE .pdf"` without pausing to ask confirmation.
   - **LinkedIn DMs:** Use the browser agent to send the referral template directly without pausing (pause only if login, 2FA, or CAPTCHA blocks).

## 4. Write Dated JSON & Dated Excel Tracker (No `message_body` Per Row)

1. Build a temporary payload `/tmp/job_hunt_run.json` containing `run_date`, `notes`, `jobs` (the applied jobs, without post-application `status` tracing), and `outreach` rows (with `channel`, `template_used`: `"gmail_draft"` or `"linkedin"`, **never** repeating `message_body` on every row).
2. Run `export_excel.py` to create today's dated JSON and dated Excel workbook (which stores **only 2 templates** — 1 `gmail_draft`, 1 `linkedin` — in `message_templates` and `Templates <YYYY-MM-DD>`, and names the main sheets with the date: `Jobs <YYYY-MM-DD>`, `Outreach <YYYY-MM-DD>`, `Templates <YYYY-MM-DD>`, `Summary <YYYY-MM-DD>`):
   ```bash
   python3 "<SOURCE_DIR>/.agents/skills/job-hunt/scripts/export_excel.py" \
     --input "/tmp/job_hunt_run.json" \
     --trackers-dir "<SOURCE_DIR>/trackers"
   ```
   This automatically deduplicates against **only the previous day's JSON** (and today's JSON if re-run same day) and writes:
   - `<SOURCE_DIR>/trackers/job_hunt_<YYYY-MM-DD>.json`
   - `<SOURCE_DIR>/trackers/Job_Hunt_Tracker_<YYYY-MM-DD>.xlsx`

## 5. Sync to Google Sheets Once (`gsheets` CLI if available)

If the `gsheets` CLI is installed, sync once at the end of the run:
1. Check `<SOURCE_DIR>/gsheets_config.json` for `spreadsheet_id`.
2. Target a dated sheet tab (e.g., `Jobs <YYYY-MM-DD>`) without storing `message_body` in every outreach row.
3. Batch-append only the new rows from today's run (`gsheets mutate batch <SPREADSHEET_ID> -f <requests.json>`). Never run destructive `clear` or `delete-*` commands unless explicitly asked.
