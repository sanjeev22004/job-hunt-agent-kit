---
name: job-hunt
description: >-
  Run Sanjeev's job-hunt workflow on demand: apply fresh .NET/C# Backend and
  Mid-Level SDE roles across LinkedIn, Naukri, HiringCafe, Y Combinator, Indeed,
  and any public job sites, prepare or send referral outreach on LinkedIn/email,
  update master_tracker.json and Job_Hunt_Tracker.xlsx, and sync to Google Sheets.
---

# Job Hunt & Referral Outreach (`/job-hunt`)

Use this skill when the user invokes `/job-hunt` or asks to find jobs, apply on portals, or draft/send referral messages and emails.

## 1. Load Context Automatically (Never Ask to Re-upload)

Resolve `<SOURCE_DIR>` as the folder containing `sanjeev_personal_profile.md` (default on this machine: `/home/unthinkable-lap/Desktop/job-hunt-agent-kit`).

1. Read `<SOURCE_DIR>/sanjeev_personal_profile.md` for target roles, tech stack, compensation, exclusions, and outreach rules.
2. **Resume Handling:**
   - On **LinkedIn** and **Naukri** job applications, use the **inbuilt/saved resume** already stored in Sanjeev's LinkedIn/Naukri account.
   - On **external portals/ATS forms** requiring a file upload and on **referral messages/emails**, use `<SOURCE_DIR>/Sanjeev Resume - SDE .pdf`.
3. Read `<SOURCE_DIR>/master_tracker.json` and `<SOURCE_DIR>/gsheets_config.json` to deduplicate jobs and contacts already processed.

### Targeting Guardrails (from Source of Truth)
- **Primary Roles:** `.NET Developer`, `Backend Engineer (.NET / C#)`, `.NET Full Stack Developer`, `Software Development Engineer (SDE / Mid-Level)`, `Backend Engineer` (1–5 YOE, positioned as 2+ YOE).
- **Location / Compensation:** Remote (India) or Hybrid/On-site in India; ₹9L–₹25L+ INR; immediate joiner; no foreign visa sponsorship required.
- **Exclude:** Internships, Graduate/Fresher, Manager/Director/VP, QA-only/Tester, and excluded stacks (`iOS`, `Android`, `PHP`, `Ruby`, `Embedded`, `Firmware`, `FPGA`, `ASIC`, `Blockchain`, `Web3`, `Crypto`, `Salesforce Admin`, `SAP`, `Oracle EBS`, `Mainframe`, `COBOL`).
- **Freshness:** Prefer postings <= 2 days old (max 3 days).

## 2. Discover Jobs Across Portals & Public Sites

Search across **all relevant public job sites and portals**, including:
1. **LinkedIn** (`linkedin.com/jobs`)
2. **Naukri** (`naukri.com`)
3. **HiringCafe** (`hiringcafe.com` / `hiring.cafe`)
4. **Y Combinator / Work at a Startup** (`workatastartup.com`, `ycombinator.com/jobs`)
5. **Indeed** (`in.indeed.com` / `indeed.com`)
6. **Other public job boards & company career pages** (e.g., Instahyre, Wellfound, Cutshort, Foundit, Glassdoor, Greenhouse, Lever, Ashby, direct company career pages)

Use web search (and Levels.fyi MCP `search-jobs` if available) to gather fresh postings and verify URLs/dates quickly. When interactive portal browsing, filtering, or application submission is requested, use the browser agent.

## 3. Referral Outreach (LinkedIn Messages & Emails)

For each prioritized company:
1. Search for **publicly listed** contacts (strict rule: **never fabricate email addresses or contact info**):
   - Up to 3 Recruiting Team (Technical Recruiter, Talent Acquisition, Hiring Manager)
   - Up to 3 Engineering Team (Software Engineer Dept)
   - Up to 3 Junior Engineers (ASE / SDE I)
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
   - **Always Attach Resume on Referrals:** Attach `<SOURCE_DIR>/Sanjeev Resume - SDE .pdf` whenever sending or drafting a referral request (both on email and on LinkedIn InMail/Messages where file attachment is supported).
   - **Email (via `gmail` CLI if available):**
     - In **unattended scheduled runs** (`AGY_UNATTENDED` is set), use `gmail mutate create-draft --to "<email>" --subject "<subject>" --body-file <file>`.
     - In **interactive runs**, send directly to verified public email addresses using `gmail mutate send-with-attachment --to "<email>" --subject "<subject>" --body-file <file> --attach "<SOURCE_DIR>/Sanjeev Resume - SDE .pdf"` without pausing to ask for confirmation.
   - **LinkedIn DMs & Portal Applications:**
     - In **interactive runs**, use the browser agent to open the portal/LinkedIn profile, select the **inbuilt LinkedIn/Naukri resume** on Easy Apply/Naukri Apply (or upload `Sanjeev Resume - SDE .pdf` on external ATS forms and referral InMail/messages), fill out application forms using best judgement and believable values consistent with Sanjeev's profile (`2` years experience, `Daffodil Software`, `Gurugram, India`, immediate joiner, `9–25 LPA` / `15 LPA` expected, B.Tech IT 91.9%), submit directly, and send referral messages preserving line breaks without pausing for confirmation (pause only if login, 2FA, or CAPTCHA requires user input).
     - In **unattended scheduled runs**, never block on logins or CAPTCHAs; log any portals/actions requiring interactive login in the Status/Notes column so Sanjeev can run `/job-hunt` interactively to finish them.

## 4. Update Local Tracker (`master_tracker.json` & `Job_Hunt_Tracker.xlsx`)

1. Pass a temporary run payload JSON (e.g., `/tmp/job_hunt_run.json`) to the bundled zero-dependency exporter (`./scripts/export_excel.py` relative to this skill directory) to merge/deduplicate into `master_tracker.json` and regenerate `Job_Hunt_Tracker.xlsx`:
   ```bash
   python3 "<SOURCE_DIR>/.agents/skills/job-hunt/scripts/export_excel.py" \
     --input "/tmp/job_hunt_run.json" \
     --master-json "<SOURCE_DIR>/master_tracker.json" \
     --master-xlsx "<SOURCE_DIR>/Job_Hunt_Tracker.xlsx"
   ```
2. Keep `master_tracker.json` and `Job_Hunt_Tracker.xlsx` as the single local tracker pair—do not create duplicate per-run Excel or markdown tracker files.

## 5. Sync to Google Sheets Once (`gsheets` CLI if available)

Sync once at the end of the run (do not update multiple trackers simultaneously during discovery):
1. Check `<SOURCE_DIR>/gsheets_config.json` for `spreadsheet_id` (or search via `gsheets readonly list "Sanjeev Job Hunt Tracker"`).
2. Read existing job URLs and contacts before appending so nothing is duplicated.
3. Batch-append only the new rows from the run using `gsheets mutate batch <SPREADSHEET_ID> -f <requests.json>` (with `"op": "append"` and `"data": [[...]]`) and update `Summary` once. Never run destructive `clear` or `delete-*` commands unless explicitly asked.
