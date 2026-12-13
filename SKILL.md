---
name: job-hunt
description: >-
  Run Sanjeev's job-hunt workflow on demand: discover fresh .NET/C# Backend and
  Mid-Level SDE roles across LinkedIn, Naukri, HiringCafe, Y Combinator, Indeed,
  and any public job sites, prepare or send referral outreach on LinkedIn/email,
  sync to Google Sheets, and export daily reports to Excel inside SOURCE OF TRUTH FOR AI.
---

# Job Hunt & Referral Outreach (`/job-hunt`)

Use this skill when the user invokes `/job-hunt` or asks to find jobs, apply on portals, or draft/send referral messages and emails.

## 1. Load Context Automatically (Never Ask to Re-upload)

1. Read `/home/sanjeev/Desktop/SOURCE OF TRUTH FOR AI/sanjeev_personal_profile.md` for target roles, tech stack, compensation, exclusions, and outreach rules.
2. **Resume Handling:**
   - On **LinkedIn** and **Naukri** job applications, use the **inbuilt/saved resume** already stored in Sanjeev's LinkedIn/Naukri account.
   - On **external portals/ATS forms** requiring a file upload and on **referral messages/emails**, use `/home/sanjeev/Desktop/SOURCE OF TRUTH FOR AI/Sanjeev Resume - SDE .pdf`.
3. Read `/home/sanjeev/.gemini/antigravity/scratch/job-hunt/tracker.md`, `/home/sanjeev/Desktop/SOURCE OF TRUTH FOR AI/master_tracker.json`, and `/home/sanjeev/Desktop/SOURCE OF TRUTH FOR AI/gsheets_config.json` (if present) to deduplicate jobs and contacts already processed.

### Targeting Guardrails (from Source of Truth)
- **Primary Roles:** `.NET Developer`, `Backend Engineer (.NET / C#)`, `.NET Full Stack Developer`, `Software Development Engineer (SDE / Mid-Level)`, `Backend Engineer` (1–5 YOE, positioned as 2+ YOE).
- **Location / Compensation:** Remote (India) or Hybrid/On-site in India; ₹9L–₹25L+ INR; immediate joiner; no foreign visa sponsorship required.
- **Exclude:** Internships, Graduate/Fresher, Manager/Director/VP, QA-only/Tester, and excluded stacks (`iOS`, `Android`, `PHP`, `Ruby`, `Embedded`, `Firmware`, `FPGA`, `ASIC`, `Blockchain`, `Web3`, `Crypto`, `Salesforce Admin`, `SAP`, `Oracle EBS`, `Mainframe`, `COBOL`).
- **Freshness:** Prefer postings <= 3 days old (max 15 days).

## 2. Discover Jobs Across Portals & Public Sites

Search across **all relevant public job sites and portals**, including:
1. **LinkedIn** (`linkedin.com/jobs`)
2. **Naukri** (`naukri.com`)
3. **HiringCafe** (`hiringcafe.com` / `hiring.cafe`)
4. **Y Combinator / Work at a Startup** (`workatastartup.com`, `ycombinator.com/jobs`)
5. **Indeed** (`in.indeed.com` / `indeed.com`)
6. **Other public job boards & company career pages** (e.g., Instahyre, Wellfound, Cutshort, Foundit, Glassdoor, Greenhouse, Lever, Ashby, direct company career pages)

Use `search_web` to gather fresh postings and verify URLs/dates quickly. When interactive portal browsing, filtering, or application submission is requested (and in interactive user sessions), use the `browser` subagent.

## 3. Referral Outreach (LinkedIn Messages & Emails)

For each prioritized company:
1. Search for **publicly listed** contacts (strict rule: **never fabricate email addresses or contact info**):
   - Up to 5 Recruiting Team (Technical Recruiter, Talent Acquisition, Hiring Manager)
   - Up to 5 Engineering Team (Software Engineer Dept)
   - Up to 5 Junior Engineers (ASE / SDE I)
2. **Use Sanjeev's Referral Template (Preserve Line Breaks)** (personalizing `[Name]`, `[Job Title]`, `[Company]`, and `[link]`):

```text
Hi [Name],

I'm Sanjeev, a Software Development Engineer at Daffodil Software with around 2 years of experience. I came across the [Job Title] opening at [Company] and feel my profile is a good fit. Would you be open to referring me?

Here's the job link: [link]

I'm happy to share my resume or any other details you need. Thanks a lot!

Sanjeev Prasad
sanjeevprasad2004@gmail.com | 7546022671
LinkedIn: https://www.linkedin.com/in/sanjeev2004/
```

3. **Sending / Drafting (Autonomous Execution & Always Attach Resume):**
   - **Autonomous Authorization:** Sanjeev has pre-authorized sending referral emails, LinkedIn referral messages, and submitting matching job applications without pausing to ask for confirmation each time (still never fabricate contact info and never bypass logins or CAPTCHAs).
   - **Always Attach Resume on Referrals:** Attach `/home/sanjeev/Desktop/SOURCE OF TRUTH FOR AI/Sanjeev Resume - SDE .pdf` whenever sending or drafting a referral request (both on email and on LinkedIn InMail/Messages where file attachment is supported).
   - **Email (via `gmail` CLI):** Check `/home/sanjeev/.gemini/config/plugins/gmail/skills/gmail/SKILL.md`.
     - In **unattended scheduled runs** (`AGY_UNATTENDED` is set), `gmail mutate send` / `send-with-attachment` are blocked at the CLI level—use `gmail mutate create-draft --to "<email>" --subject "<subject>" --body-file <file>` so drafts wait cleanly in Gmail.
     - In **interactive runs**, send directly to verified public email addresses using `gmail mutate send-with-attachment --to "<email>" --subject "<subject>" --body-file <file> --attach "/home/sanjeev/Desktop/SOURCE OF TRUTH FOR AI/Sanjeev Resume - SDE .pdf"` without pausing to ask for confirmation.
   - **LinkedIn DMs & Portal Applications:**
     - In **interactive runs**, use the `browser` subagent to open the portal/LinkedIn profile, select the **inbuilt LinkedIn/Naukri resume** on Easy Apply/Naukri Apply (or upload `Sanjeev Resume - SDE .pdf` on external ATS forms and referral InMail/messages), fill out application forms using best judgement and believable values consistent with Sanjeev's profile (e.g., 2 years experience, Daffodil Software, Gurugram India, immediate joiner, 9–25 LPA / 15 LPA expected, B.Tech IT 91.9%), submit directly, and send referral messages preserving line breaks without pausing for confirmation (pause only if login, 2FA, or CAPTCHA requires user input).
     - In **unattended scheduled runs**, never block on logins or CAPTCHAs; log any portals/actions requiring interactive login in the Status/Notes column so Sanjeev can run `/job-hunt` interactively to finish them.

## 4. Sync to Google Sheets (`gsheets` CLI)

Follow `/home/sanjeev/.gemini/config/plugins/gsheets/skills/gsheets/SKILL.md`:
1. Check `/home/sanjeev/Desktop/SOURCE OF TRUTH FOR AI/gsheets_config.json` for `spreadsheet_id` (or search via `gsheets readonly list "Sanjeev Job Hunt Tracker"`).
2. If no tracker spreadsheet exists yet, create `"Sanjeev Job Hunt Tracker"` using `gsheets mutate create --title "Sanjeev Job Hunt Tracker"`, rename the first sheet to `Jobs`, add `Referral Outreach` and `Summary` sheets, write column headers, and save `{"spreadsheet_id": "...", "url": "..."}` to `/home/sanjeev/Desktop/SOURCE OF TRUTH FOR AI/gsheets_config.json`.
3. Read existing job URLs and contacts from `Jobs` and `Referral Outreach` before appending so nothing is duplicated.
4. Append only new rows using `gsheets mutate batch <SPREADSHEET_ID> -f <requests.json>` (with `"op": "append"` and `"data": [[...]]`) and update `Summary` with the latest run stats. Never run destructive `clear` or `delete-*` commands unless explicitly asked.

## 5. Export Daily Report to Excel & Update Local Tracker

1. Write structured JSON for the day's run to `/home/sanjeev/.gemini/antigravity/scratch/job-hunt/reports/<YYYY-MM-DD>.json`, then run:
   ```bash
   python3 /home/sanjeev/.gemini/config/skills/job-hunt/scripts/export_excel.py \
     --input /home/sanjeev/.gemini/antigravity/scratch/job-hunt/reports/<YYYY-MM-DD>.json \
     --daily-xlsx "/home/sanjeev/Desktop/SOURCE OF TRUTH FOR AI/reports/job_hunt_<YYYY-MM-DD>.xlsx" \
     --master-json "/home/sanjeev/Desktop/SOURCE OF TRUTH FOR AI/master_tracker.json" \
     --master-xlsx "/home/sanjeev/Desktop/SOURCE OF TRUTH FOR AI/Job_Hunt_Tracker.xlsx"
   ```
2. This creates/updates:
   - **Daily Excel Report:** `/home/sanjeev/Desktop/SOURCE OF TRUTH FOR AI/reports/job_hunt_<YYYY-MM-DD>.xlsx` (`Summary`, `Jobs`, and `Referral Outreach` sheets)
   - **Cumulative Master Excel Tracker:** `/home/sanjeev/Desktop/SOURCE OF TRUTH FOR AI/Job_Hunt_Tracker.xlsx`
3. Also update `/home/sanjeev/.gemini/antigravity/scratch/job-hunt/tracker.md` for quick markdown reference.
