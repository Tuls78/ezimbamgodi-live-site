#!/usr/bin/env python3
import argparse
import csv
import os
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REVIEW_FILE = os.path.join(ROOT, "data", "import_state", "low_confidence_review.csv")

REQUIRED_HEADERS = [
    "review_date",
    "source_file",
    "line_no",
    "message_hash",
    "route",
    "confidence",
    "reason",
    "suggested_target_file",
    "message_excerpt",
    "status",
    "resolved_on",
    "review_note",
]


def ensure_review_file():
    os.makedirs(os.path.dirname(REVIEW_FILE), exist_ok=True)
    if not os.path.exists(REVIEW_FILE):
        with open(REVIEW_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=REQUIRED_HEADERS)
            writer.writeheader()
        return

    with open(REVIEW_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        existing_headers = reader.fieldnames or []

    if all(h in existing_headers for h in REQUIRED_HEADERS):
        return

    merged_headers = list(existing_headers)
    for h in REQUIRED_HEADERS:
        if h not in merged_headers:
            merged_headers.append(h)

    for row in rows:
        for h in REQUIRED_HEADERS:
            row.setdefault(h, "")

    with open(REVIEW_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=merged_headers)
        writer.writeheader()
        writer.writerows(rows)


def read_rows():
    ensure_review_file()
    with open(REVIEW_FILE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_rows(rows):
    if not rows:
        with open(REVIEW_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=REQUIRED_HEADERS)
            writer.writeheader()
        return

    headers = list(rows[0].keys())
    for h in REQUIRED_HEADERS:
        if h not in headers:
            headers.append(h)

    with open(REVIEW_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def cmd_list(args):
    rows = read_rows()
    target_status = (args.status or "").strip().lower()
    if target_status:
        rows = [r for r in rows if (r.get("status", "").strip().lower() == target_status)]

    if not rows:
        print("No matching low-confidence rows.")
        return

    print("low_confidence_review.csv")
    for r in rows:
        print(
            "- hash={hash} status={status} route={route} src={src}:{line}".format(
                hash=r.get("message_hash", ""),
                status=r.get("status", ""),
                route=r.get("route", ""),
                src=r.get("source_file", ""),
                line=r.get("line_no", ""),
            )
        )


def resolve_rows(rows, decision, note, message_hash=None, source_file=None, line_no=None, all_pending=False):
    decision = decision.strip().lower()
    if decision not in {"accepted", "rejected"}:
        raise ValueError("decision must be accepted or rejected")

    updated = 0
    today = datetime.now().strftime("%Y-%m-%d")

    for r in rows:
        status = (r.get("status", "").strip().lower())
        if not all_pending and not ((message_hash and r.get("message_hash", "") == message_hash) or (source_file and line_no and r.get("source_file", "") == source_file and r.get("line_no", "") == str(line_no))):
            continue
        if all_pending and status != "pending":
            continue

        r["status"] = decision
        r["resolved_on"] = today
        if note:
            r["review_note"] = note
        updated += 1

    return updated


def cmd_resolve(args):
    rows = read_rows()

    by_hash = bool(args.message_hash)
    by_source = bool(args.source_file and args.line_no is not None)
    by_all_pending = bool(args.all_pending)

    chosen = [by_hash, by_source, by_all_pending]
    if sum(1 for x in chosen if x) != 1:
        raise SystemExit("Use exactly one selector: --message-hash OR (--source-file and --line-no) OR --all-pending")

    updated = resolve_rows(
        rows,
        decision=args.decision,
        note=args.note,
        message_hash=args.message_hash,
        source_file=args.source_file,
        line_no=args.line_no,
        all_pending=args.all_pending,
    )

    if updated == 0:
        print("No rows were updated.")
        return

    write_rows(rows)
    print(f"Updated rows: {updated} -> status={args.decision.lower()}")


def build_parser():
    p = argparse.ArgumentParser(description="Review helper for low-confidence WhatsApp imports")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List review rows")
    p_list.add_argument("--status", default="pending", help="Filter by status (default: pending)")
    p_list.set_defaults(func=cmd_list)

    p_resolve = sub.add_parser("resolve", help="Mark review rows accepted/rejected")
    p_resolve.add_argument("--decision", required=True, choices=["accepted", "rejected", "ACCEPTED", "REJECTED"], help="Decision status")
    p_resolve.add_argument("--message-hash", help="Resolve one row by message hash")
    p_resolve.add_argument("--source-file", help="Resolve one row by source file")
    p_resolve.add_argument("--line-no", type=int, help="Resolve one row by line number when using --source-file")
    p_resolve.add_argument("--all-pending", action="store_true", help="Resolve all pending rows in one action")
    p_resolve.add_argument("--note", default="", help="Optional review note")
    p_resolve.set_defaults(func=cmd_resolve)

    return p


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
