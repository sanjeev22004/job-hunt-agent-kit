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
  mkdir -p "$CONFIG_DIR/skills" "$CONFIG_DIR/sidecars/daily-job-hunt" "$HOME/.gemini/antigravity/scratch/job-hunt/reports"
  rm -rf "$CONFIG_DIR/skills/job-hunt"
  cp -r "$SKILL_SRC" "$CONFIG_DIR/skills/job-hunt"
  cp "$SKILL_SRC/SKILL.md" "$SOURCE_DIR/SKILL.md"

  cat > "$CONFIG_DIR/sidecars/daily-job-hunt/sidecar.json" <<JSON
{
  "builtin": "schedule",
  "args": [
    "CRON_TZ=Asia/Kolkata 0 12 * * *",
    "agentapi",
    "new-conversation",
    "--",
    "Read $CONFIG_DIR/skills/job-hunt/SKILL.md and $SOURCE_DIR/sanjeev_personal_profile.md, then execute the daily job hunt workflow. Search LinkedIn, Naukri, HiringCafe, Y Combinator, Indeed, and other public job sites for fresh matching .NET/C# Backend and Mid-Level SDE roles in India or Remote India. Deduplicate against $SOURCE_DIR/master_tracker.json. Find publicly listed referral contacts (never fabricate emails) and prepare/send outreach using Sanjeev's multi-line template (Daffodil Software, always attach resume). Sync to Google Sheets ($SOURCE_DIR/gsheets_config.json) and export Excel reports into $SOURCE_DIR/reports/ and $SOURCE_DIR/Job_Hunt_Tracker.xlsx."
  ],
  "restart_policy": "always",
  "display_name": "Daily Job Hunt & Referral Outreach",
  "description": "Every day at 12:00 PM (Asia/Kolkata), searches public job portals for matching .NET/Backend SDE roles, prepares outreach, syncs Google Sheets, and exports Excel reports.",
  "agent_permissions": {
    "workspace_uris": [
      "file://$HOME/.gemini/antigravity/scratch/job-hunt",
      "file://$SOURCE_DIR"
    ],
    "access_grants": [
      "read_file($SOURCE_DIR)",
      "write_file($SOURCE_DIR)",
      "read_file($CONFIG_DIR/skills/job-hunt)",
      "read_file($CONFIG_DIR/plugins/gmail/skills/gmail)",
      "read_file($CONFIG_DIR/plugins/gsheets/skills/gsheets)",
      "read_file($HOME/.gemini/antigravity/scratch/job-hunt)",
      "write_file($HOME/.gemini/antigravity/scratch/job-hunt)",
      "command(python3 $CONFIG_DIR/skills/job-hunt/scripts/export_excel.py)",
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
