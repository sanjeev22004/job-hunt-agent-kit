#!/usr/bin/env bash
set -euo pipefail

SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_SRC="$SOURCE_DIR/.agents/skills/job-hunt"
CONFIG_DIR="${GEMINI_CONFIG_DIR:-$HOME/.gemini/config}"

usage() {
  cat <<EOF
Usage: $(basename "$0") [OPTION]

Run or install Sanjeev's zero-setup Job Hunt & Referral Outreach workflow.

Options:
  (no args)     Run interactive /job-hunt via Antigravity CLI (agy)
  --headless    Run a single non-interactive /job-hunt pass via agy -p
  --install     Install /job-hunt skill and daily 12:00 PM automation into $CONFIG_DIR
  --help        Show this help message
EOF
}

install_kit() {
  mkdir -p "$CONFIG_DIR/skills" "$CONFIG_DIR/sidecars/daily-job-hunt"
  rm -rf "$CONFIG_DIR/skills/job-hunt"
  cp -r "$SKILL_SRC" "$CONFIG_DIR/skills/job-hunt"

  cat > "$CONFIG_DIR/sidecars/daily-job-hunt/sidecar.json" <<JSON
{
  "builtin": "schedule",
  "args": [
    "CRON_TZ=Asia/Kolkata 0 12 * * *",
    "agentapi",
    "new-conversation",
    "--",
    "Read $CONFIG_DIR/skills/job-hunt/SKILL.md, $SOURCE_DIR/guardrails.md, $SOURCE_DIR/sanjeev_personal_profile.md, and $SOURCE_DIR/mostly_asked_question.md, then execute the daily job hunt workflow. Run export_excel.py --prev-context to read ONLY the previous day's JSON in $SOURCE_DIR/trackers. Target 20+ fresh (<= 2 days old) matching .NET/C# Backend and Mid-Level SDE roles across different sites (LinkedIn, Naukri, HiringCafe, YC Work at a Startup, Indeed, quantmloop.ai, and company career pages) (apply and ask for referrals only; forget about discovering backlogs and do not trace status of applied applications). Use ONLY Sanjeev's referral template (Daffodil Software, always attach resume) for Gmail and LinkedIn. Record any assumed screening answers in $SOURCE_DIR/mostly_asked_question.md. Save today's dated JSON and dated Excel via export_excel.py (storing only 2 message templates—1 gmail_draft, 1 linkedin—without message_body per outreach row), and batch-sync to Google Sheets ($SOURCE_DIR/gsheets_config.json) once at the end if available."
  ],
  "restart_policy": "always",
  "display_name": "Daily Job Hunt & Referral Outreach",
  "description": "Every day at 12:00 PM (Asia/Kolkata), applies to 20+ fresh (<=2d) matching .NET/Backend SDE roles across multiple sites (including quantmloop.ai), requests referrals, logs dated JSON/Excel trackers, and syncs Google Sheets once.",
  "agent_permissions": {
    "workspace_uris": [
      "file://$SOURCE_DIR"
    ],
    "access_grants": [
      "read_file($SOURCE_DIR)",
      "write_file($SOURCE_DIR)",
      "read_file($CONFIG_DIR/skills/job-hunt)",
      "read_file($CONFIG_DIR/plugins/gmail/skills/gmail)",
      "read_file($CONFIG_DIR/plugins/gsheets/skills/gsheets)",
      "command(python3 $CONFIG_DIR/skills/job-hunt/scripts/export_excel.py)",
      "command(python3 $SOURCE_DIR/.agents/skills/job-hunt/scripts/export_excel.py)",
      "command(gmail readonly)",
      "command(gmail mutate create-draft)",
      "command(gsheets readonly)",
      "command(gsheets mutate batch)",
      "command(gsheets mutate write)",
      "command(gsheets mutate append)"
    ]
  }
}
JSON

  echo "Installed global skill to: $CONFIG_DIR/skills/job-hunt"
  echo "Installed automation to:   $CONFIG_DIR/sidecars/daily-job-hunt/sidecar.json"
  echo "Note: Enable 'Daily Job Hunt & Referral Outreach' in the Automations dashboard."
}

case "${1:-}" in
  --help|-h)
    usage
    ;;
  --install)
    install_kit
    ;;
  --headless)
    exec agy --add-dir "$SOURCE_DIR" -p "/job-hunt"
    ;;
  "")
    exec agy --add-dir "$SOURCE_DIR" -i "/job-hunt"
    ;;
  *)
    echo "Unknown option: $1" >&2
    usage >&2
    exit 1
    ;;
esac
