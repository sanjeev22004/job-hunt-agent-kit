# Unanswered Questions (Pending User Verification)

> **Purpose:** Tracks screening or profile questions whose answers cannot be verified from `sanjeev_personal_profile.md`, `mostly_asked_question.md`, or `guardrails.md`.
> **Rule:** Check for duplicates before adding, and log any unverifiable question here with question, context, missing information, and date.
> **How to Answer:** Type your verified answer after `**Answer:**` for any pending question below and save the file. When the background watcher (`./run_job_hunt.sh --watch` / `job-hunt-question-sync.service`) is running, it automatically syncs answered items into `mostly_asked_question.md` **5 minutes after your last save** (it also syncs automatically at the start of any session or job-hunt run, or immediately via `python3 .agents/skills/job-hunt/scripts/manage_questions.py sync`).

---

## Pending Questions

<!-- No pending questions yet. Entries added via manage_questions.py follow this format:
- **Question:** <question text>
  **Context:** <where/why the question came up>
  **Missing Information:** <what could not be verified from available sources>
  **Date:** <YYYY-MM-DD>
  **Answer:**
-->
