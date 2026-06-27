#!/usr/bin/env python3
import argparse
import csv
import os
from datetime import date, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRINTS_DIR = os.path.join(ROOT, "sprints")
SESSION_LOG = os.path.join(SPRINTS_DIR, "session_log.csv")
TASKS_CSV = os.path.join(SPRINTS_DIR, "sprint_tasks_live.csv")
TRACKER_MD = os.path.join(SPRINTS_DIR, "SPRINTS_LIVE_TRACKER.md")


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def append_csv_row(path, row):
    file_exists = os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "session_date",
                "event",
                "session_id",
                "sprint_id",
                "summary",
                "key_insights",
                "decisions",
                "status_change",
                "task_updates",
                "completed_on",
            ],
        )
        if not file_exists or os.path.getsize(path) == 0:
            writer.writeheader()
        writer.writerow(row)


def sprint_metrics(sprint_id):
    rows = read_csv(TASKS_CSV)
    rows = [r for r in rows if r.get("sprint_id", "").strip() == sprint_id]
    if not rows:
        return 0.0, "Planned"

    progress_vals = []
    statuses = []
    for r in rows:
        try:
            progress_vals.append(float((r.get("progress_pct") or "0").strip()))
        except Exception:
            progress_vals.append(0.0)
        statuses.append((r.get("status") or "").strip().lower())

    avg = sum(progress_vals) / len(progress_vals)
    if all(s in ["done", "completed"] for s in statuses):
        status = "Done"
    elif any(s == "blocked" for s in statuses):
        status = "Blocked"
    elif any(s in ["in progress", "active"] for s in statuses):
        status = "Active"
    else:
        status = "Planned"
    return avg, status


def update_tracker_row(sprint_id):
    if not os.path.exists(TRACKER_MD):
        return False
    with open(TRACKER_MD, "r", encoding="utf-8") as f:
        lines = f.readlines()

    avg, status = sprint_metrics(sprint_id)
    today = str(date.today())
    updated = False

    for i, line in enumerate(lines):
        if line.strip().startswith(f"| {sprint_id} "):
            parts = [p.strip() for p in line.strip().split("|")]
            # parts format: ['', 'S1', 'Week', 'Goal', 'Status', 'Progress', 'Owner', 'Last Update', '']
            if len(parts) >= 8:
                parts[4] = status
                parts[5] = f"{avg:.0f}"
                parts[7] = today
                lines[i] = "| " + " | ".join(parts[1:-1]) + " |\n"
                updated = True
            break

    if updated:
        with open(TRACKER_MD, "w", encoding="utf-8") as f:
            f.writelines(lines)
    return updated


def make_session_id(sprint_id):
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"{sprint_id}-{ts}"


def run_start(sprint_id):
    os.system(f'python3 "{os.path.join(ROOT, "tools", "weekly_status.py")}"')
    sid = make_session_id(sprint_id)
    append_csv_row(
        SESSION_LOG,
        {
            "session_date": str(date.today()),
            "event": "start",
            "session_id": sid,
            "sprint_id": sprint_id,
            "summary": "Session started",
            "key_insights": "",
            "decisions": "",
            "status_change": "",
            "task_updates": "",
            "completed_on": "",
        },
    )
    update_tracker_row(sprint_id)
    print(f"Session start logged: {sid}")


def run_end(args):
    sid = args.session_id or make_session_id(args.sprint)
    append_csv_row(
        SESSION_LOG,
        {
            "session_date": str(date.today()),
            "event": "end",
            "session_id": sid,
            "sprint_id": args.sprint,
            "summary": args.summary,
            "key_insights": args.insights,
            "decisions": args.decisions,
            "status_change": args.status_change,
            "task_updates": args.task_updates,
            "completed_on": args.completed_on or "",
        },
    )
    updated = update_tracker_row(args.sprint)
    print(f"Session end logged: {sid}")
    print(f"Tracker updated: {'yes' if updated else 'no'}")


def main():
    parser = argparse.ArgumentParser(description="Session start/end automation")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_start = sub.add_parser("start")
    p_start.add_argument("--sprint", required=True)

    p_end = sub.add_parser("end")
    p_end.add_argument("--sprint", required=True)
    p_end.add_argument("--session-id", default="")
    p_end.add_argument("--summary", required=True)
    p_end.add_argument("--insights", default="")
    p_end.add_argument("--decisions", default="")
    p_end.add_argument("--status-change", default="")
    p_end.add_argument("--task-updates", default="")
    p_end.add_argument("--completed-on", default="")

    args = parser.parse_args()
    if args.cmd == "start":
        run_start(args.sprint)
    else:
        run_end(args)


if __name__ == "__main__":
    main()
