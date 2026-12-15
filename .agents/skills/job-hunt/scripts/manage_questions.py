#!/usr/bin/env python3
"""Idempotent manager for unanswered_question.md and mostly_asked_question.md."""

import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import time

UNANSWERED_FILENAME = "unanswered_question.md"
MOSTLY_ASKED_FILENAME = "mostly_asked_question.md"
VERIFIED_SECTION_HEADER = "## 3. Verified Answers (User-Provided)"

DEFAULT_UNANSWERED_HEADER = """# Unanswered Questions (Pending User Verification)

> **Purpose:** Tracks screening or profile questions whose answers cannot be verified from `sanjeev_personal_profile.md`, `mostly_asked_question.md`, `Sanjeev Resume - SDE .pdf`, or `guardrails.md`.
> **Rule:** Never fabricate, guess, or hallucinate missing information. Check for duplicates before adding, and log any unverifiable question here with question, context, missing information, and date.
> **How to Answer:** Type your verified answer after `**Answer:**` for any pending question below, then run `python3 .agents/skills/job-hunt/scripts/manage_questions.py sync` (or it will sync automatically at the start of the next run) to move answered items into `mostly_asked_question.md`.

---

## Pending Questions
"""

EMPTY_PENDING_COMMENT = """<!-- No pending questions yet. Entries added via manage_questions.py follow this format:
- **Question:** <question text>
  **Context:** <where/why the question came up>
  **Missing Information:** <what could not be verified from available sources>
  **Date:** <YYYY-MM-DD>
  **Answer:**
-->"""

DEFAULT_MOSTLY_ASKED_HEADER = """# Mostly Asked Questions & Form Answers

> **Purpose:** Stores verified, standardized answers to common application screening questions so all future applications stay 100% consistent without hallucinating or fabricating unknown details.
> **Rule:** Check this file, `sanjeev_personal_profile.md`, and `Sanjeev Resume - SDE .pdf` before filling any screening form. If an answer cannot be verified from available sources, do NOT guess or fabricate—add it to `unanswered_question.md` using `manage_questions.py add`.
"""

PLACEHOLDER_ANSWERS = {
    "",
    "pending",
    "tbd",
    "todo",
    "unanswered",
    "[pending]",
    "<pending>",
    "[answer]",
    "<answer>",
    "none yet",
    "to be answered",
}

Q_LINE_RE = re.compile(r"^\s*[-*]\s*\*\*(?:Q|Question):\*\*\s*(.+?)\s*$", re.IGNORECASE)
A_LINE_RE = re.compile(r"^\s*\*\*(?:A|Answer):\*\*\s*(.*?)\s*$", re.IGNORECASE)
FIELD_RE = re.compile(
    r"^\s*(?:[-*]\s*)?\*\*(Question|Q|Context|Missing Information|Missing Info|Missing|Date|Answer|A):\*\*\s*(.*?)\s*$",
    re.IGNORECASE,
)
COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)


def resolve_base_dir(explicit_base: str | None) -> str:
    """Resolve the job-hunt-agent-kit root directory."""
    if explicit_base:
        return os.path.abspath(explicit_base)
    cwd = os.getcwd()
    if os.path.exists(os.path.join(cwd, MOSTLY_ASKED_FILENAME)) or os.path.exists(
        os.path.join(cwd, UNANSWERED_FILENAME)
    ):
        return cwd
    cur = os.path.dirname(os.path.abspath(__file__))
    for _ in range(5):
        if os.path.exists(os.path.join(cur, MOSTLY_ASKED_FILENAME)) or os.path.exists(
            os.path.join(cur, UNANSWERED_FILENAME)
        ):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return cwd


def normalize_question(text: str) -> str:
    """Normalize a question string for case- and punctuation-insensitive deduplication."""
    cleaned = text.strip()
    cleaned = cleaned.strip("`\"'*")
    cleaned = re.sub(r"\s+", " ", cleaned).lower()
    cleaned = cleaned.rstrip("?.!: ")
    return cleaned


def is_real_answer(answer: str) -> bool:
    """Return True if answer contains a non-empty, non-placeholder value."""
    stripped = answer.strip().strip("`").strip()
    return stripped.lower() not in PLACEHOLDER_ANSWERS


def format_answer_for_mostly_asked(answer: str) -> str:
    """Format an answer cleanly for mostly_asked_question.md."""
    cleaned = re.sub(r"\s+", " ", answer.strip())
    if cleaned.startswith("`") and cleaned.endswith("`") and len(cleaned) >= 2:
        return cleaned
    if "`" in cleaned:
        return cleaned
    return f"`{cleaned}`"


def parse_mostly_asked(content: str) -> dict[str, dict[str, str]]:
    """Parse Q&A pairs from mostly_asked_question.md keyed by normalized question."""
    qa_map: dict[str, dict[str, str]] = {}
    lines = content.splitlines()
    current_q: str | None = None
    for line in lines:
        qm = Q_LINE_RE.match(line)
        if qm:
            current_q = qm.group(1).strip()
            continue
        if current_q is not None:
            am = A_LINE_RE.match(line)
            if am:
                ans = am.group(1).strip()
                norm = normalize_question(current_q)
                if norm and norm not in qa_map:
                    qa_map[norm] = {"question": current_q, "answer": ans}
                current_q = None
                continue
            if line.strip().startswith("---") or line.strip().startswith("#"):
                current_q = None
    return qa_map


def split_unanswered_sections(content: str) -> tuple[str, str]:
    """Split unanswered_question.md into (header_including_heading, body)."""
    marker = "## Pending Questions"
    idx = content.find(marker)
    if idx == -1:
        return DEFAULT_UNANSWERED_HEADER, content
    end_of_line = content.find("\n", idx)
    if end_of_line == -1:
        return content + "\n", ""
    return content[: end_of_line + 1], content[end_of_line + 1 :]


def parse_unanswered_entries(content: str) -> tuple[str, list[dict[str, str]]]:
    """Parse unanswered_question.md into (header, list of question entry dicts)."""
    header, body = split_unanswered_sections(content)
    body_no_comments = COMMENT_RE.sub("", body)

    entries: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    active_field: str | None = None

    field_aliases = {
        "question": "question",
        "q": "question",
        "context": "context",
        "missing information": "missing_info",
        "missing info": "missing_info",
        "missing": "missing_info",
        "date": "date",
        "answer": "answer",
        "a": "answer",
    }

    for raw_line in body_no_comments.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped == "---":
            active_field = None
            continue

        fm = FIELD_RE.match(raw_line)
        if fm:
            label = field_aliases[fm.group(1).lower()]
            val = fm.group(2).strip()
            if label == "question":
                if current is not None and current.get("question"):
                    entries.append(current)
                current = {
                    "question": val,
                    "context": "",
                    "missing_info": "",
                    "date": "",
                    "answer": "",
                }
                active_field = "question"
            elif current is not None:
                current[label] = val
                active_field = label
            continue

        # Handle multiline continuation under an active field (e.g., Answer on next line)
        if current is not None and active_field and (raw_line.startswith("  ") or raw_line.startswith("\t")):
            existing = current[active_field]
            current[active_field] = f"{existing} {stripped}".strip() if existing else stripped

    if current is not None and current.get("question"):
        entries.append(current)

    return header, entries


def render_unanswered(header: str, entries: list[dict[str, str]]) -> str:
    """Render unanswered_question.md deterministically."""
    parts = [header.rstrip("\n"), ""]
    if not entries:
        parts.append(EMPTY_PENDING_COMMENT)
    else:
        for idx, entry in enumerate(entries):
            if idx > 0:
                parts.append("")
            parts.append(f"- **Question:** {entry['question'].strip()}")
            parts.append(f"  **Context:** {entry.get('context', '').strip()}")
            parts.append(f"  **Missing Information:** {entry.get('missing_info', '').strip()}")
            parts.append(f"  **Date:** {entry.get('date', '').strip()}")
            ans = entry.get("answer", "").strip()
            parts.append(f"  **Answer:** {ans}" if ans else "  **Answer:**")
    return "\n".join(parts) + "\n"


def append_verified_answers(mostly_content: str, items: list[tuple[str, str]]) -> str:
    """Append verified (question, answer) pairs to mostly_asked_question.md cleanly."""
    if not items:
        return mostly_content

    formatted_lines = []
    for q, a in items:
        formatted_lines.append(f"- **Q:** {q.strip()}")
        formatted_lines.append(f"  **A:** {format_answer_for_mostly_asked(a)}")

    base = mostly_content.rstrip("\n")
    if VERIFIED_SECTION_HEADER in base:
        return base + "\n" + "\n".join(formatted_lines) + "\n"

    return (
        base
        + "\n\n---\n\n"
        + VERIFIED_SECTION_HEADER
        + "\n\n"
        + "\n".join(formatted_lines)
        + "\n"
    )


def load_files(unanswered_path: str, mostly_path: str) -> tuple[str, str]:
    """Read both markdown files, initializing defaults in memory if absent."""
    if os.path.exists(unanswered_path):
        with open(unanswered_path, "r", encoding="utf-8") as f:
            unanswered_content = f.read()
    else:
        unanswered_content = DEFAULT_UNANSWERED_HEADER + "\n" + EMPTY_PENDING_COMMENT + "\n"

    if os.path.exists(mostly_path):
        with open(mostly_path, "r", encoding="utf-8") as f:
            mostly_content = f.read()
    else:
        mostly_content = DEFAULT_MOSTLY_ASKED_HEADER + "\n"

    return unanswered_content, mostly_content


def write_if_changed(path: str, old_content: str | None, new_content: str) -> bool:
    """Write file only when content differs or file does not yet exist."""
    if os.path.exists(path) and old_content == new_content:
        return False
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(new_content)
    return True


def cmd_sync(unanswered_path: str, mostly_path: str) -> dict:
    """Move all answered entries from unanswered_question.md to mostly_asked_question.md idempotently."""
    old_unanswered = open(unanswered_path, "r", encoding="utf-8").read() if os.path.exists(unanswered_path) else None
    old_mostly = open(mostly_path, "r", encoding="utf-8").read() if os.path.exists(mostly_path) else None

    unanswered_content, mostly_content = load_files(unanswered_path, mostly_path)
    qa_map = parse_mostly_asked(mostly_content)
    header, entries = parse_unanswered_entries(unanswered_content)

    # Deduplicate pending entries in-memory while keeping answered ones prioritized
    deduped_entries: dict[str, dict[str, str]] = {}
    for entry in entries:
        norm = normalize_question(entry["question"])
        if not norm:
            continue
        if norm not in deduped_entries or (
            not is_real_answer(deduped_entries[norm].get("answer", ""))
            and is_real_answer(entry.get("answer", ""))
        ):
            deduped_entries[norm] = entry

    remaining: list[dict[str, str]] = []
    to_append: list[tuple[str, str]] = []
    moved: list[dict[str, str]] = []
    already_present: list[str] = []

    for norm, entry in deduped_entries.items():
        ans = entry.get("answer", "").strip()
        if is_real_answer(ans):
            if norm in qa_map:
                already_present.append(entry["question"])
            else:
                to_append.append((entry["question"], ans))
                qa_map[norm] = {"question": entry["question"], "answer": ans}
                moved.append({"question": entry["question"], "answer": ans})
        elif norm in qa_map:
            # Already answered in mostly_asked_question.md; drop redundant unanswered entry
            already_present.append(entry["question"])
        else:
            remaining.append(entry)

    new_mostly = append_verified_answers(mostly_content, to_append)
    new_unanswered = render_unanswered(header, remaining)

    mostly_changed = write_if_changed(mostly_path, old_mostly, new_mostly)
    unanswered_changed = write_if_changed(unanswered_path, old_unanswered, new_unanswered)

    return {
        "action": "sync",
        "moved_count": len(moved),
        "moved": moved,
        "already_in_mostly_asked": already_present,
        "remaining_unanswered": len(remaining),
        "changed": mostly_changed or unanswered_changed,
    }


def cmd_add(
    unanswered_path: str,
    mostly_path: str,
    question: str,
    context: str,
    missing_info: str,
    date_str: str,
) -> dict:
    """Add an unanswered question if not already in mostly_asked_question.md or unanswered_question.md."""
    old_unanswered = open(unanswered_path, "r", encoding="utf-8").read() if os.path.exists(unanswered_path) else None
    unanswered_content, mostly_content = load_files(unanswered_path, mostly_path)

    norm = normalize_question(question)
    if not norm:
        raise ValueError("Question text cannot be empty.")

    qa_map = parse_mostly_asked(mostly_content)
    if norm in qa_map:
        return {
            "action": "add",
            "status": "already_answered",
            "question": qa_map[norm]["question"],
            "existing_answer": qa_map[norm]["answer"],
            "changed": False,
        }

    header, entries = parse_unanswered_entries(unanswered_content)
    for existing in entries:
        if normalize_question(existing["question"]) == norm:
            return {
                "action": "add",
                "status": "duplicate_unanswered",
                "question": existing["question"],
                "date": existing.get("date", ""),
                "changed": False,
            }

    entries.append(
        {
            "question": question.strip(),
            "context": context.strip(),
            "missing_info": missing_info.strip(),
            "date": date_str.strip(),
            "answer": "",
        }
    )
    new_unanswered = render_unanswered(header, entries)
    changed = write_if_changed(unanswered_path, old_unanswered, new_unanswered)

    return {
        "action": "add",
        "status": "added",
        "question": question.strip(),
        "date": date_str.strip(),
        "total_unanswered": len(entries),
        "changed": changed,
    }


def cmd_answer(unanswered_path: str, mostly_path: str, question: str, answer: str) -> dict:
    """Record a verified answer for an unanswered question and move it to mostly_asked_question.md."""
    if not is_real_answer(answer):
        raise ValueError("Provided answer is empty or a placeholder.")

    old_unanswered = open(unanswered_path, "r", encoding="utf-8").read() if os.path.exists(unanswered_path) else None
    old_mostly = open(mostly_path, "r", encoding="utf-8").read() if os.path.exists(mostly_path) else None
    unanswered_content, mostly_content = load_files(unanswered_path, mostly_path)

    norm = normalize_question(question)
    if not norm:
        raise ValueError("Question text cannot be empty.")

    qa_map = parse_mostly_asked(mostly_content)
    header, entries = parse_unanswered_entries(unanswered_content)

    matched_question = question.strip()
    remaining: list[dict[str, str]] = []
    removed_from_unanswered = False
    for entry in entries:
        if normalize_question(entry["question"]) == norm:
            matched_question = entry["question"]
            removed_from_unanswered = True
        else:
            remaining.append(entry)

    if norm in qa_map:
        new_unanswered = render_unanswered(header, remaining)
        unanswered_changed = (
            write_if_changed(unanswered_path, old_unanswered, new_unanswered)
            if removed_from_unanswered
            else False
        )
        return {
            "action": "answer",
            "status": "already_answered",
            "question": qa_map[norm]["question"],
            "existing_answer": qa_map[norm]["answer"],
            "removed_duplicate_unanswered": removed_from_unanswered,
            "changed": unanswered_changed,
        }

    new_mostly = append_verified_answers(mostly_content, [(matched_question, answer)])
    mostly_changed = write_if_changed(mostly_path, old_mostly, new_mostly)

    unanswered_changed = False
    if removed_from_unanswered:
        new_unanswered = render_unanswered(header, remaining)
        unanswered_changed = write_if_changed(unanswered_path, old_unanswered, new_unanswered)

    return {
        "action": "answer",
        "status": "answered_and_moved" if removed_from_unanswered else "added_verified",
        "question": matched_question,
        "answer": answer.strip(),
        "remaining_unanswered": len(remaining),
        "changed": mostly_changed or unanswered_changed,
    }


def cmd_check(unanswered_path: str, mostly_path: str, question: str) -> dict:
    """Check whether a question exists in mostly_asked_question.md or unanswered_question.md."""
    unanswered_content, mostly_content = load_files(unanswered_path, mostly_path)
    norm = normalize_question(question)

    qa_map = parse_mostly_asked(mostly_content)
    if norm in qa_map:
        return {
            "action": "check",
            "status": "found_in_mostly_asked",
            "question": qa_map[norm]["question"],
            "answer": qa_map[norm]["answer"],
        }

    _, entries = parse_unanswered_entries(unanswered_content)
    for entry in entries:
        if normalize_question(entry["question"]) == norm:
            return {
                "action": "check",
                "status": "found_in_unanswered",
                "question": entry["question"],
                "date": entry.get("date", ""),
                "answer": entry.get("answer", ""),
            }

    return {
        "action": "check",
        "status": "not_found",
        "question": question.strip(),
    }


def cmd_list(unanswered_path: str, mostly_path: str) -> dict:
    """List pending unanswered questions and counts."""
    unanswered_content, mostly_content = load_files(unanswered_path, mostly_path)
    qa_map = parse_mostly_asked(mostly_content)
    _, entries = parse_unanswered_entries(unanswered_content)
    return {
        "mostly_asked_count": len(qa_map),
        "unanswered_count": len(entries),
        "unanswered": entries,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Idempotent manager for unanswered_question.md and mostly_asked_question.md."
    )
    parser.add_argument("--base-dir", help="Workspace directory containing the question markdown files.")
    parser.add_argument("--unanswered", help="Explicit path to unanswered_question.md.")
    parser.add_argument("--mostly-asked", help="Explicit path to mostly_asked_question.md.")

    sub = parser.add_subparsers(dest="command", required=True)

    sync_p = sub.add_parser(
        "sync",
        help="Move answered questions from unanswered_question.md to mostly_asked_question.md.",
    )
    sync_p.add_argument(
        "--hook",
        action="store_true",
        help="Read stdin payload and emit valid SessionStart hook JSON on stdout.",
    )

    watch_p = sub.add_parser(
        "watch",
        help="Watch unanswered_question.md and auto-sync after a debounce delay following file save.",
    )
    watch_p.add_argument(
        "--debounce",
        type=float,
        default=300.0,
        help="Seconds to wait after the last save before syncing (default: 300 = 5 minutes).",
    )
    watch_p.add_argument(
        "--interval",
        type=float,
        default=2.0,
        help="Polling interval in seconds (default: 2.0).",
    )
    sub.add_parser("list", help="List counts and current unanswered questions.")

    add_p = sub.add_parser("add", help="Add an unanswered question if not already present in either file.")
    add_p.add_argument("--question", required=True, help="The screening or profile question.")
    add_p.add_argument("--context", required=True, help="Job/platform/form context where it appeared.")
    add_p.add_argument("--missing", required=True, help="Specific information missing from available sources.")
    add_p.add_argument(
        "--date",
        default=datetime.date.today().isoformat(),
        help="Date YYYY-MM-DD (defaults to today).",
    )

    ans_p = sub.add_parser("answer", help="Provide an answer and move the question to mostly_asked_question.md.")
    ans_p.add_argument("--question", required=True, help="Question text to answer.")
    ans_p.add_argument("--answer", required=True, help="Verified answer from user.")

    chk_p = sub.add_parser("check", help="Check if a question already exists in either file.")
    chk_p.add_argument("--question", required=True, help="Question text to look up.")

    return parser


def format_hook_output(result: dict) -> dict:
    """Format sync result as a valid Antigravity SessionStart hook JSON response."""
    if result.get("moved_count", 0) > 0:
        moved_qs = ", ".join(item["question"] for item in result["moved"])
        return {
            "injectSteps": [
                {
                    "systemMessage": {
                        "systemMessage": (
                            f"Synced {result['moved_count']} answered question(s) from "
                            f"unanswered_question.md to mostly_asked_question.md: {moved_qs}"
                        )
                    }
                }
            ]
        }
    return {}


def file_sha256(path: str) -> str | None:
    """Return SHA-256 hex digest of a file, or None if it does not exist."""
    if not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def has_pending_answered_entries(unanswered_path: str) -> bool:
    """Return True if unanswered_question.md currently contains any answered entry."""
    if not os.path.exists(unanswered_path):
        return False
    with open(unanswered_path, "r", encoding="utf-8") as f:
        content = f.read()
    _, entries = parse_unanswered_entries(content)
    return any(is_real_answer(entry.get("answer", "")) for entry in entries)


def cmd_watch(unanswered_path: str, mostly_path: str, interval: float, debounce: float) -> None:
    """Watch unanswered_question.md and sync `debounce` seconds after the last save."""
    last_hash = file_sha256(unanswered_path)
    pending_sync_at: float | None = None

    if has_pending_answered_entries(unanswered_path):
        mtime = os.path.getmtime(unanswered_path)
        pending_sync_at = mtime + max(0.0, debounce)

    print(
        json.dumps(
            {
                "action": "watch",
                "status": "started",
                "unanswered_path": unanswered_path,
                "mostly_path": mostly_path,
                "debounce_seconds": debounce,
                "interval_seconds": interval,
                "initial_sync_scheduled": pending_sync_at is not None,
            }
        ),
        flush=True,
    )
    try:
        while True:
            try:
                cur_hash = file_sha256(unanswered_path)
                now = time.time()
                if cur_hash != last_hash:
                    last_hash = cur_hash
                    pending_sync_at = now + max(0.0, debounce)
                    print(
                        json.dumps(
                            {
                                "action": "watch",
                                "status": "save_detected",
                                "sync_in_seconds": max(0.0, debounce),
                                "scheduled_at": datetime.datetime.fromtimestamp(pending_sync_at).isoformat(),
                            }
                        ),
                        flush=True,
                    )

                if pending_sync_at is not None and now >= pending_sync_at:
                    result = cmd_sync(unanswered_path, mostly_path)
                    last_hash = file_sha256(unanswered_path)
                    pending_sync_at = None
                    if result.get("changed"):
                        print(json.dumps(result, ensure_ascii=False), flush=True)
            except OSError:
                pass
            time.sleep(max(0.1, interval))
    except KeyboardInterrupt:
        print(json.dumps({"action": "watch", "status": "stopped"}), flush=True)


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    base_dir = resolve_base_dir(args.base_dir)
    unanswered_path = args.unanswered or os.path.join(base_dir, UNANSWERED_FILENAME)
    mostly_path = args.mostly_asked or os.path.join(base_dir, MOSTLY_ASKED_FILENAME)

    try:
        if args.command == "sync":
            if args.hook and not sys.stdin.isatty():
                sys.stdin.read()
            result = cmd_sync(unanswered_path, mostly_path)
            if args.hook:
                result = format_hook_output(result)
        elif args.command == "watch":
            cmd_watch(unanswered_path, mostly_path, args.interval, args.debounce)
            return
        elif args.command == "add":
            result = cmd_add(
                unanswered_path,
                mostly_path,
                args.question,
                args.context,
                args.missing,
                args.date,
            )
        elif args.command == "answer":
            result = cmd_answer(unanswered_path, mostly_path, args.question, args.answer)
        elif args.command == "check":
            result = cmd_check(unanswered_path, mostly_path, args.question)
        elif args.command == "list":
            result = cmd_list(unanswered_path, mostly_path)
        else:
            parser.error(f"Unknown command: {args.command}")
            return
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        sys.exit(1)

    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
