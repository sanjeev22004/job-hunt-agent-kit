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
  (no args)         Run interactive /job-hunt via Antigravity CLI (agy)
  --headless        Run a single non-interactive /job-hunt pass via agy -p
  --watch           Run real-time watcher (auto-syncs 5 min after saving unanswered_question.md)
  --install-watcher Install and start systemd --user service for 5-min post-save auto-sync
  --install         Install /job-hunt skill, daily 12:00 PM automation, and question watcher
  --help            Show this help message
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
    "Read $CONFIG_DIR/skills/job-hunt/SKILL.md, $SOURCE_DIR/guardrails.md, $SOURCE_DIR/sanjeev_personal_profile.md, $SOURCE_DIR/mostly_asked_question.md, and $SOURCE_DIR/unanswered_question.md, then execute the daily job hunt workflow. Run manage_questions.py sync to idempotently move any newly answered questions from unanswered_question.md to mostly_asked_question.md, and run export_excel.py --prev-context to read ONLY the previous day's JSON in $SOURCE_DIR/trackers. Target 20+ fresh (<= 2 days old) matching .NET/C# Backend and Mid-Level SDE roles across different sites (LinkedIn, Naukri, HiringCafe, YC Work at a Startup, Indeed, quantmloop.ai, and company career pages) (apply and ask for referrals only; forget about discovering backlogs and do not trace status of applied applications). Use ONLY Sanjeev's referral template (Daffodil Software, always attach Sanjeev Resume - SDE .pdf for both Gmail and LinkedIn referrals). Never fabricate or hallucinate unknown information; log any unverifiable screening questions to $SOURCE_DIR/unanswered_question.md via manage_questions.py add (checking for duplicates). Save today's dated JSON and dated Excel via export_excel.py (storing only 2 message templates—1 gmail_draft, 1 linkedin—without message_body per outreach row), and batch-sync to Google Sheets ($SOURCE_DIR/gsheets_config.json) once at the end if available."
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
      "command(python3 $CONFIG_DIR/skills/job-hunt/scripts/manage_questions.py)",
      "command(python3 $SOURCE_DIR/.agents/skills/job-hunt/scripts/manage_questions.py)",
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

install_watcher() {
  local unit_dir="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
  local unit_file="$unit_dir/job-hunt-question-sync.service"
  mkdir -p "$unit_dir"

  cat > "$unit_file" <<UNIT
[Unit]
Description=Sanjeev Job Hunt Real-Time Question Sync (5-min post-save debounce)
After=default.target

[Service]
Type=simple
WorkingDirectory=$SOURCE_DIR
ExecStart=/usr/bin/env python3 "$SOURCE_DIR/.agents/skills/job-hunt/scripts/manage_questions.py" --base-dir "$SOURCE_DIR" watch --debounce 300 --interval 2
Restart=always
RestartSec=5

[Install]
WantedBy=default.target
UNIT

  echo "Installed systemd user unit: $unit_file"
  if command -v systemctl >/dev/null 2>&1 && systemctl --user daemon-reload >/dev/null 2>&1; then
    systemctl --user enable --now job-hunt-question-sync.service
    echo "Enabled and started: job-hunt-question-sync.service"
  else
    echo "Note: Could not reach systemd --user bus in this shell. Start manually with:"
    echo "  systemctl --user daemon-reload && systemctl --user enable --now job-hunt-question-sync.service"
    echo "Or run in foreground:"
    echo "  $0 --watch"
  fi
}

case "${1:-}" in
  --help|-h)
    usage
    ;;
  --install)
    install_kit
    install_watcher
    ;;
  --install-watcher)
    install_watcher
    ;;
  --watch)
    exec python3 "$SKILL_SRC/scripts/manage_questions.py" --base-dir "$SOURCE_DIR" watch --debounce 300 --interval 2
    ;;
  --headless)
    python3 "$SKILL_SRC/scripts/manage_questions.py" --base-dir "$SOURCE_DIR" sync >/dev/null
    exec agy --add-dir "$SOURCE_DIR" -p "/job-hunt"
    ;;
  "")
    python3 "$SKILL_SRC/scripts/manage_questions.py" --base-dir "$SOURCE_DIR" sync >/dev/null
    exec agy --add-dir "$SOURCE_DIR" -i "/job-hunt"
    ;;
  *)
    echo "Unknown option: $1" >&2
    usage >&2
    exit 1
    ;;
esac
