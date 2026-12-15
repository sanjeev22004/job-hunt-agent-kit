# Job Hunt Guardrails (Source of Truth)

All AI agents executing Sanjeev's job hunt workflow MUST follow these guardrails without exception.

---

## 1. Run Scope (No 20-Job Restriction)
- **Apply & Request Referrals Across Sites (No 20-Job Cap):** Target **20+ fresh matching jobs from different sites** per run (not restricted to 20 jobs).
- **Target Job Websites:** `LinkedIn`, `Naukri`, `HiringCafe`, `YC Work at a Startup`, `Indeed`, `quantmloop.ai` (`https://quantmloop.ai`), and direct company career pages.
- **Forget About Discovering:** Do **not** build discovery backlogs or log unapplied `"Discovered"` jobs. Find qualifying jobs, apply, and request referrals.
- **No Status Tracing:** Do **not** trace, poll, check, or update the post-application status of already-applied jobs (do not check LinkedIn Applied Jobs, Naukri application status, Workday portals, or email for application updates).

---

## 2. Job Freshness & Deduplication
- **Strict Freshness Limit:** Only consider postings **<= 2 days old** (48 hours max). Reject anything older than 2 days.
- **Previous-Day-Only Deduplication:**
  - Do **not** read all historical JSON files.
  - Because only `<= 2 days` fresh jobs are targeted, checking the previous day's JSON (and today's) is sufficient to prevent duplicate applications.

---

## 3. Targeting & Exclusions
- **Target Roles (India / Remote India only):**
  1. `.NET Developer` / `Backend Engineer (.NET / C#)`
  2. `.NET Full Stack Developer`
  3. `Software Development Engineer (SDE / Mid-Level)`
  4. `Backend Engineer` / `Software Engineer`
- **Experience Band:** 1–5 years of experience (positioned as `2+` years of experience).
- **Excluded Seniority / Roles:** Internships, Graduate/Fresher programs, Manager, Director, VP, QA-only, Tester.
- **Excluded Tech Stacks:** `iOS`, `Android`, `PHP`, `Ruby`, `Embedded`, `Firmware`, `FPGA`, `ASIC`, `Blockchain`, `Web3`, `Crypto`, `Salesforce Admin`, `SAP`, `Oracle EBS`, `Mainframe`, `COBOL`.
- **Location & Work Authorization:** Remote (India) or Hybrid/On-site anywhere in India. Legally authorized to work in **India** only; does **not** hold or require foreign visa sponsorship.
- **Compensation & Notice Period:** Target `₹9L–₹25L INR` (`15 LPA` expected, minimum `₹9L+` walk-away). Immediate joiner (`0` days notice).

---

## 4. Resume & Form-Filling Rules
- **Never Ask to Re-upload:** Load `Sanjeev Resume - SDE .pdf` and profile details automatically.
- **Inbuilt Resume vs. PDF Upload:**
  - On **LinkedIn Easy Apply** and **Naukri**, use the **inbuilt/saved resume**, use can also use Naukri agent (Neo)
  - On **external ATS portals** requiring upload, attach `Sanjeev Resume - SDE .pdf`.
  - **LinkedIn Referral Resume Attachment:** Whenever requesting a referral through LinkedIn (DM, InMail, or follow-up message after connecting), **always attach `Sanjeev Resume - SDE .pdf`** in the LinkedIn message composer. Also attach `Sanjeev Resume - SDE .pdf` on all referral emails/drafts.
- **Unknown Information & Hallucination Prevention (`mostly_asked_question.md` & `unanswered_question.md`):**
  - At the start of each run, execute `python3 .agents/skills/job-hunt/scripts/manage_questions.py sync` so any questions Sanjeev answered in `unanswered_question.md` are automatically moved to `mostly_asked_question.md` (idempotently).
  - Check `sanjeev_personal_profile.md`, `mostly_asked_question.md`, before answering application form questions.

- **Autonomous Execution & Safety:**
  - Do not pause to ask permission before submitting applications or sending referral requests.
  - **Pause only** for login walls, 2FA, or CAPTCHAs (never attempt to bypass CAPTCHAs or anti-bot gates), have 5 min timeout after that you will move to next site skipping it.

---

## 5. Referral Outreach & Template Rules
- **Use ONLY the Referral Template:** Use **only** Sanjeev's exact referral template (preserving line breaks, current company **`Daffodil Software`**) for **all** Gmail emails/drafts and LinkedIn messages. Do not invent custom or alternative outreach templates.
- **No Fabricated Contacts:** Never fabricate email addresses or contact info; use only publicly listed contacts or verified company emails.
- **Contact Targets Per Company :**
  - Up to 3 Recruiting Team (Technical Recruiter, Talent Acquisition, Hiring Manager)
  - Up to 3 Engineering Team (Software Engineer Dept)
  - Up to 3 Junior Engineers (ASE / SDE I)
- **Tracker Storage Rule (No Repeated `message_body`):**
  - Do **not** store `message_body` in every outreach row.
  - Store only **2 templates** per run (`gmail_draft` and `linkedin`) in top-level `message_templates` (JSON) and in the `Templates <DATE>` Excel sheet.

---

## 6. Dated Output Files
- Write a **new JSON file** and a **new Excel workbook** for each run date in `trackers/`:
  - `trackers/job_hunt_<YYYY-MM-DD>.json`
  - `trackers/Job_Hunt_Tracker_<YYYY-MM-DD>.xlsx`
- Inside the Excel workbook, the main sheet titles include the date (`Jobs <YYYY-MM-DD>`, `Outreach <YYYY-MM-DD>`, `Templates <YYYY-MM-DD>`, `Summary <YYYY-MM-DD>`).
