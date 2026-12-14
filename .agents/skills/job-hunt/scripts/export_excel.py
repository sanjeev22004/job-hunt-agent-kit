#!/usr/bin/env python3
"""Zero-dependency Excel (.xlsx) exporter for Sanjeev's Job Hunt reports and master tracker."""

import argparse
import json
import os
import zipfile
from xml.sax.saxutils import escape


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
        "<sheetViews><sheetView workbookViewId=\"0\"/></sheetViews>",
        "<sheetData>",
    ]
    for r_idx, row in enumerate(rows, start=1):
        lines.append(f'<row r="{r_idx}">')
        style_attr = ' s="1"' if (has_header and r_idx == 1) else ""
        for c_idx, val in enumerate(row, start=1):
            ref = f"{col_letter(c_idx)}{r_idx}"
            text = "" if val is None else str(val)
            # Strip ASCII control chars disallowed in XML 1.0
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
        '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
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


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Job Hunt JSON data to Excel (.xlsx).")
    parser.add_argument("--input", help="Optional path to run JSON input file to merge into master.")
    parser.add_argument("--daily-xlsx", help="Optional output path for dated Excel report.")
    parser.add_argument("--master-json", help="Cumulative master JSON path to merge/deduplicate.")
    parser.add_argument("--master-xlsx", help="Cumulative master Excel output path.")
    args = parser.parse_args()

    if not args.input and not (args.master_json and args.master_xlsx):
        parser.error("Provide --input and/or both --master-json and --master-xlsx.")

    run_date = ""
    jobs = []
    outreach = []
    notes = ""
    if args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            data = json.load(f)
        run_date = data.get("run_date", "")
        jobs = data.get("jobs", [])
        outreach = data.get("outreach", [])
        notes = data.get("notes", "")

    job_headers = ["Date", "Company", "Job Title", "Portal", "Job URL", "Location / Mode", "Posted", "Match Score", "Status", "Notes"]
    job_keys = ["date", "company", "title", "portal", "url", "location", "posted", "match_score", "status", "notes"]

    outreach_headers = ["Date", "Company", "Contact Name", "Role / Team", "Channel", "Contact / Profile URL", "Subject", "Message Body", "Status"]
    outreach_keys = ["date", "company", "contact_name", "role_team", "channel", "contact_url", "subject", "message_body", "status"]

    if args.daily_xlsx:
        summary_rows = [
            ["Metric", "Value"],
            ["Run Date", run_date],
            ["New Jobs Found", str(len(jobs))],
            ["Referral Contacts / Drafts", str(len(outreach))],
            ["Notes", notes],
        ]

        write_xlsx(
            args.daily_xlsx,
            [
                ("Summary", summary_rows),
                ("Jobs", normalize_rows(job_headers, jobs, job_keys)),
                ("Referral Outreach", normalize_rows(outreach_headers, outreach, outreach_keys)),
            ],
        )

    if args.master_json and args.master_xlsx:
        if os.path.exists(args.master_json):
            with open(args.master_json, "r", encoding="utf-8") as f:
                master = json.load(f)
        else:
            master = {"runs": [], "jobs": [], "outreach": []}

        if args.input:
            seen_urls = {j.get("url") for j in master["jobs"] if j.get("url")}
            for j in jobs:
                if j.get("url") not in seen_urls:
                    master["jobs"].append(j)
                    if j.get("url"):
                        seen_urls.add(j["url"])

            seen_contacts = {
                (o.get("company"), o.get("contact_name"), o.get("channel"), o.get("contact_url"))
                for o in master["outreach"]
            }
            for o in outreach:
                key = (o.get("company"), o.get("contact_name"), o.get("channel"), o.get("contact_url"))
                if key not in seen_contacts:
                    master["outreach"].append(o)
                    seen_contacts.add(key)

            master["runs"].append({
                "run_date": run_date,
                "new_jobs": len(jobs),
                "new_outreach": len(outreach),
                "notes": notes,
            })

            os.makedirs(os.path.dirname(os.path.abspath(args.master_json)), exist_ok=True)
            with open(args.master_json, "w", encoding="utf-8") as f:
                json.dump(master, f, indent=2, ensure_ascii=False)
        elif master.get("runs"):
            run_date = master["runs"][-1].get("run_date", "")

        master_summary = [
            ["Metric", "Value"],
            ["Last Run Date", run_date],
            ["Total Tracked Jobs", str(len(master["jobs"]))],
            ["Total Referral Outreach", str(len(master["outreach"]))],
            ["Total Runs", str(len(master["runs"]))],
        ]
        write_xlsx(
            args.master_xlsx,
            [
                ("Summary", master_summary),
                ("Jobs", normalize_rows(job_headers, master["jobs"], job_keys)),
                ("Referral Outreach", normalize_rows(outreach_headers, master["outreach"], outreach_keys)),
            ],
        )


if __name__ == "__main__":
    main()
