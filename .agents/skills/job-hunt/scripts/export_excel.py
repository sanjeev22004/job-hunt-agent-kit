#!/usr/bin/env python3
"""Zero-dependency dated JSON & Excel (.xlsx) tracker exporter for Sanjeev's Job Hunt."""

import argparse
import datetime
import json
import os
import re
import zipfile
from xml.sax.saxutils import escape

REFERRAL_TEMPLATE = (
    "Hi [Name],\n\n"
    "I'm Sanjeev, a Software Development Engineer at Daffodil Software with around 2 years of experience. "
    "I came across the [Job Title] opening at [Company] and feel my profile is a good fit. "
    "Would you be open to referring me?\n\n"
    "Here's the job link: [link]\n\n"
    "I'm happy to share my resume or any other details you need. Thanks a lot!\n\n"
    "Sanjeev Prasad\n"
    "sanjeevprasad2004@gmail.com | 7546022671\n"
    "LinkedIn: https://www.linkedin.com/in/sanjeev2004/"
)

DEFAULT_MESSAGE_TEMPLATES = {
    "gmail_draft": REFERRAL_TEMPLATE,
    "linkedin": REFERRAL_TEMPLATE,
}

DATED_JSON_RE = re.compile(r"^job_hunt_(\d{4}-\d{2}-\d{2})\.json$")

JOB_HEADERS = [
    "Date",
    "Company",
    "Job Title",
    "Portal",
    "Job URL",
    "Location / Mode",
    "Posted",
    "Notes",
]
JOB_KEYS = ["date", "company", "title", "portal", "url", "location", "posted", "notes"]

OUTREACH_HEADERS = [
    "Date",
    "Company",
    "Contact Name",
    "Role / Team",
    "Channel",
    "Contact / Profile URL",
    "Subject",
    "Template Used",
]
OUTREACH_KEYS = [
    "date",
    "company",
    "contact_name",
    "role_team",
    "channel",
    "contact_url",
    "subject",
    "template_used",
]


def col_letter(idx: int) -> str:
    """Convert 1-based column index to Excel column letters (1 -> A, 27 -> AA)."""
    letters = []
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        letters.append(chr(65 + rem))
    return "".join(reversed(letters))


def build_sheet_xml(rows: list[list[str]], has_header: bool = True) -> str:
    """Build OOXML worksheet XML with inline strings and header bold styling."""
    lines = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
        '<sheetViews><sheetView workbookViewId="0"/></sheetViews>',
        "<sheetData>",
    ]
    for r_idx, row in enumerate(rows, start=1):
        lines.append(f'<row r="{r_idx}">')
        style_attr = ' s="1"' if (has_header and r_idx == 1) else ""
        for c_idx, val in enumerate(row, start=1):
            ref = f"{col_letter(c_idx)}{r_idx}"
            text = "" if val is None else str(val)
            clean = "".join(ch for ch in text if ch in ("\t", "\n", "\r") or ord(ch) >= 32)
            lines.append(
                f'<c r="{ref}" t="inlineStr"{style_attr}><is><t xml:space="preserve">{escape(clean)}</t></is></c>'
            )
        lines.append("</row>")
    lines.extend(["</sheetData>", "</worksheet>"])
    return "\n".join(lines)


def write_xlsx(output_path: str, sheets: list[tuple[str, list[list[str]]]]) -> None:
    """Write a multi-sheet .xlsx workbook using pure standard library modules."""
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>',
    ]
    workbook_sheets = []
    wb_rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
        '<Relationship Id="rIdStyles" Type="application/vnd.openxmlformats-officedocument.spreadsheetml.styles" Target="styles.xml"/>'.replace(
            "/styles", "/relationships/styles"
        ),
    ]

    for idx, (name, _) in enumerate(sheets, start=1):
        safe_name = escape(name[:31])
        content_types.append(
            f'<Override PartName="/xl/worksheets/sheet{idx}.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
        workbook_sheets.append(f'<sheet name="{safe_name}" sheetId="{idx}" r:id="rId{idx}"/>')
        wb_rels.append(
            f'<Relationship Id="rId{idx}" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            f'Target="worksheets/sheet{idx}.xml"/>'
        )

    content_types.append("</Types>")
    wb_rels.append("</Relationships>")

    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )

    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        "<sheets>" + "".join(workbook_sheets) + "</sheets></workbook>"
    )

    styles_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<fonts count="2">'
        '<font><sz val="11"/><name val="Calibri"/></font>'
        '<font><b/><sz val="11"/><name val="Calibri"/></font>'
        "</fonts>"
        '<fills count="2">'
        '<fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill>'
        "</fills>"
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="2">'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
        "</cellXfs>"
        "</styleSheet>"
    )

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", "\n".join(content_types))
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", "\n".join(wb_rels))
        zf.writestr("xl/styles.xml", styles_xml)
        for idx, (_, rows) in enumerate(sheets, start=1):
            zf.writestr(f"xl/worksheets/sheet{idx}.xml", build_sheet_xml(rows))


def normalize_rows(headers: list[str], items: list[dict], keys: list[str]) -> list[list[str]]:
    rows = [headers]
    for item in items:
        rows.append([str(item.get(k, "")) for k in keys])
    return rows


def sanitize_job(job: dict, default_date: str) -> dict:
    """Keep job fields without post-application status tracing."""
    return {
        "date": job.get("date") or default_date,
        "company": job.get("company", ""),
        "title": job.get("title", ""),
        "portal": job.get("portal", ""),
        "url": job.get("url", ""),
        "location": job.get("location", ""),
        "posted": job.get("posted", ""),
        "notes": job.get("notes", ""),
    }


def sanitize_outreach(item: dict, default_date: str) -> dict:
    """Strip message_body and status; keep only metadata and template_used."""
    channel = item.get("channel", "")
    template_used = item.get("template_used")
    if not template_used:
        template_used = "gmail_draft" if ("gmail" in channel.lower() or "mail" in channel.lower()) else "linkedin"
    return {
        "date": item.get("date") or default_date,
        "company": item.get("company", ""),
        "contact_name": item.get("contact_name", ""),
        "role_team": item.get("role_team", ""),
        "channel": channel,
        "contact_url": item.get("contact_url", ""),
        "subject": item.get("subject", ""),
        "template_used": template_used,
    }


def normalize_templates(raw: dict | None) -> dict[str, str]:
    """Ensure only the 2 referral templates (gmail_draft, linkedin) are stored."""
    if not isinstance(raw, dict):
        return dict(DEFAULT_MESSAGE_TEMPLATES)
    return {
        "gmail_draft": str(raw.get("gmail_draft") or DEFAULT_MESSAGE_TEMPLATES["gmail_draft"]),
        "linkedin": str(raw.get("linkedin") or DEFAULT_MESSAGE_TEMPLATES["linkedin"]),
    }


def find_previous_day_json(trackers_dir: str, run_date: str) -> str | None:
    """Find ONLY the previous day's JSON (or the single most recent prior dated JSON)."""
    if not os.path.isdir(trackers_dir):
        return None
    target_dt = datetime.date.fromisoformat(run_date)
    yesterday = (target_dt - datetime.timedelta(days=1)).isoformat()
    yesterday_path = os.path.join(trackers_dir, f"job_hunt_{yesterday}.json")
    if os.path.exists(yesterday_path):
        return yesterday_path

    candidates: list[tuple[str, str]] = []
    for fname in os.listdir(trackers_dir):
        m = DATED_JSON_RE.match(fname)
        if m and m.group(1) < run_date:
            candidates.append((m.group(1), os.path.join(trackers_dir, fname)))
    if not candidates:
        return None
    candidates.sort(key=lambda pair: pair[0], reverse=True)
    return candidates[0][1]


def load_dedup_sets(trackers_dir: str, run_date: str) -> tuple[str | None, str | None, set[str], set[tuple[str, str, str, str]], dict | None]:
    """Load ONLY the previous day's JSON and today's JSON (if present) for deduplication."""
    prev_path = find_previous_day_json(trackers_dir, run_date)
    today_path = os.path.join(trackers_dir, f"job_hunt_{run_date}.json")
    today_exists = today_path if os.path.exists(today_path) else None

    seen_urls: set[str] = set()
    seen_contacts: set[tuple[str, str, str, str]] = set()
    today_data: dict | None = None

    for path, is_today in ((prev_path, False), (today_exists, True)):
        if not path:
            continue
        with open(path, "r", encoding="utf-8") as f:
            doc = json.load(f)
        if is_today:
            today_data = doc
        for j in doc.get("jobs", []):
            if j.get("url"):
                seen_urls.add(j["url"])
        for o in doc.get("outreach", []):
            seen_contacts.add((
                o.get("company", ""),
                o.get("contact_name", ""),
                o.get("channel", ""),
                o.get("contact_url", ""),
            ))

    return prev_path, today_exists, seen_urls, seen_contacts, today_data


def build_workbook_sheets(run_date: str, jobs: list[dict], outreach: list[dict], templates: dict[str, str], notes: str) -> list[tuple[str, list[list[str]]]]:
    """Build Excel sheets with the date in every sheet title (Jobs as main sheet)."""
    template_rows = [
        ["Template Key", "Channel", "Referral Template"],
        ["gmail_draft", "Gmail Draft", templates["gmail_draft"]],
        ["linkedin", "LinkedIn", templates["linkedin"]],
    ]
    summary_rows = [
        ["Metric", "Value"],
        ["Run Date", run_date],
        ["Jobs Applied", str(len(jobs))],
        ["Referral Outreach Count", str(len(outreach))],
        ["Stored Message Templates", "2 (gmail_draft, linkedin)"],
        ["Notes", notes],
    ]
    return [
        (f"Jobs {run_date}", normalize_rows(JOB_HEADERS, jobs, JOB_KEYS)),
        (f"Outreach {run_date}", normalize_rows(OUTREACH_HEADERS, outreach, OUTREACH_KEYS)),
        (f"Templates {run_date}", template_rows),
        (f"Summary {run_date}", summary_rows),
    ]


def auto_sync_questions(trackers_dir: str) -> dict | None:
    """Best-effort idempotent sync of unanswered_question.md -> mostly_asked_question.md."""
    base_dir = os.path.dirname(os.path.abspath(trackers_dir))
    unans_path = os.path.join(base_dir, "unanswered_question.md")
    mostly_path = os.path.join(base_dir, "mostly_asked_question.md")
    if not (os.path.exists(unans_path) and os.path.exists(mostly_path)):
        return None
    scripts_dir = os.path.dirname(os.path.abspath(__file__))
    if not os.path.exists(os.path.join(scripts_dir, "manage_questions.py")):
        return None
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "manage_questions", os.path.join(scripts_dir, "manage_questions.py")
    )
    if spec is None or spec.loader is None:
        return None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.cmd_sync(unans_path, mostly_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Export dated Job Hunt JSON and Excel (.xlsx) tracker.")
    parser.add_argument("--input", help="Path to run JSON payload to merge into today's dated tracker.")
    parser.add_argument("--date", help="Run date YYYY-MM-DD (defaults to input run_date or today).")
    parser.add_argument("--trackers-dir", default="trackers", help="Directory for dated JSON and Excel files.")
    parser.add_argument("--out-json", help="Optional explicit output JSON path.")
    parser.add_argument("--out-xlsx", help="Optional explicit output Excel path.")
    parser.add_argument("--prev-context", action="store_true", help="Print seen URLs/contacts from ONLY the previous day's JSON (and today's if present).")
    args = parser.parse_args()

    run_date = args.date
    data: dict = {}
    if args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not run_date:
            run_date = data.get("run_date")
    if not run_date:
        run_date = datetime.date.today().isoformat()

    prev_path, today_exists, seen_urls, seen_contacts, today_data = load_dedup_sets(args.trackers_dir, run_date)

    if args.prev_context:
        question_sync = auto_sync_questions(args.trackers_dir)
        print(json.dumps({
            "run_date": run_date,
            "previous_json": prev_path,
            "today_json": today_exists,
            "question_sync": question_sync,
            "seen_urls": sorted(seen_urls),
            "seen_contacts": [list(c) for c in sorted(seen_contacts)],
        }, indent=2, ensure_ascii=False))
        return

    if not args.input and not today_data:
        parser.error("Provide --input (or --prev-context) when today's dated JSON does not exist yet.")

    existing_jobs = [sanitize_job(j, run_date) for j in (today_data or {}).get("jobs", [])]
    existing_outreach = [sanitize_outreach(o, run_date) for o in (today_data or {}).get("outreach", [])]
    notes_parts = [n for n in [(today_data or {}).get("notes", ""), data.get("notes", "")] if n]
    notes = " | ".join(notes_parts)

    templates = normalize_templates(data.get("message_templates") or (today_data or {}).get("message_templates"))

    # Merge new jobs deduplicated against ONLY previous day's JSON + today's JSON
    for raw_job in data.get("jobs", []):
        job = sanitize_job(raw_job, run_date)
        url = job.get("url")
        if url and url in seen_urls:
            continue
        existing_jobs.append(job)
        if url:
            seen_urls.add(url)

    # Merge new outreach rows without message_body
    for raw_outreach in data.get("outreach", []):
        item = sanitize_outreach(raw_outreach, run_date)
        key = (item["company"], item["contact_name"], item["channel"], item["contact_url"])
        if key in seen_contacts:
            continue
        existing_outreach.append(item)
        seen_contacts.add(key)

    out_json_path = args.out_json or os.path.join(args.trackers_dir, f"job_hunt_{run_date}.json")
    out_xlsx_path = args.out_xlsx or os.path.join(args.trackers_dir, f"Job_Hunt_Tracker_{run_date}.xlsx")

    os.makedirs(os.path.dirname(os.path.abspath(out_json_path)), exist_ok=True)
    output_doc = {
        "run_date": run_date,
        "previous_day_checked": prev_path,
        "message_templates": templates,
        "notes": notes,
        "jobs": existing_jobs,
        "outreach": existing_outreach,
    }
    with open(out_json_path, "w", encoding="utf-8") as f:
        json.dump(output_doc, f, indent=2, ensure_ascii=False)

    sheets = build_workbook_sheets(run_date, existing_jobs, existing_outreach, templates, notes)
    write_xlsx(out_xlsx_path, sheets)

    print(json.dumps({
        "run_date": run_date,
        "previous_day_checked": prev_path,
        "json_written": out_json_path,
        "xlsx_written": out_xlsx_path,
        "jobs_count": len(existing_jobs),
        "outreach_count": len(existing_outreach),
    }, indent=2))


if __name__ == "__main__":
    main()
