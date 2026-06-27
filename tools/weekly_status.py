#!/usr/bin/env python3
import csv
import os
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = os.path.join(ROOT, "data", "live")
SPRINT_TASKS = os.path.join(ROOT, "sprints", "sprint_tasks_live.csv")
SESSION_LOG = os.path.join(ROOT, "sprints", "session_log.csv")
ADDITIONAL_BUCKET = os.path.join(ROOT, "sprints", "additional_todo_later.csv")
FINANCE_RECONCILE = os.path.join(ROOT, "tools", "finance_reconcile.py")

TODAY = datetime.now().date()
WEEK_START = TODAY - timedelta(days=TODAY.weekday())


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def in_this_week(date_str):
    if not date_str:
        return False
    try:
        d = datetime.strptime(date_str.strip(), "%Y-%m-%d").date()
        return d >= WEEK_START and d <= TODAY
    except Exception:
        return False


def fnum(v):
    try:
        return float(v)
    except Exception:
        return 0.0


def one_line(s):
    s = (s or "").strip()
    return s if s else "-"


def summarize_shifts():
    rows = read_csv(os.path.join(LIVE, "daily_shift_log.csv"))
    wk = [r for r in rows if in_this_week(r.get("log_date", ""))]
    meters = sum(fnum(r.get("meters_advanced", 0)) for r in wk)
    water_vals = [fnum(r.get("water_lpm", 0)) for r in wk if r.get("water_lpm", "") != ""]
    water_avg = sum(water_vals) / len(water_vals) if water_vals else 0.0
    fuel = sum(fnum(r.get("fuel_liters", 0)) for r in wk)
    return len(wk), meters, water_avg, fuel


def summarize_water():
    rows = read_csv(os.path.join(LIVE, "water_log.csv"))
    wk = [r for r in rows if in_this_week(r.get("log_date", ""))]
    uptime_vals = [fnum(r.get("uptime_pct", 0)) for r in wk if r.get("uptime_pct", "") != ""]
    uptime_avg = sum(uptime_vals) / len(uptime_vals) if uptime_vals else 0.0
    issues = sum(1 for r in wk if one_line(r.get("issues", "")) != "-")
    return len(wk), uptime_avg, issues


def summarize_samples():
    rows = read_csv(os.path.join(LIVE, "sample_chain.csv"))
    wk = [r for r in rows if in_this_week(r.get("sample_date", ""))]
    sent = sum(1 for r in wk if one_line(r.get("sent_to_lab_date", "")) != "-")
    pending = sum(1 for r in wk if one_line(r.get("assay_result_gt", "")) == "-")
    assays = [fnum(r.get("assay_result_gt", 0)) for r in wk if one_line(r.get("assay_result_gt", "")) != "-"]
    avg_gt = sum(assays) / len(assays) if assays else 0.0
    return len(wk), sent, pending, avg_gt


def summarize_costs_equity():
    costs = read_csv(os.path.join(LIVE, "cost_log.csv"))
    equity = read_csv(os.path.join(LIVE, "equity_ledger.csv"))
    wk_costs = [r for r in costs if in_this_week(r.get("cost_date", ""))]
    wk_equity = [r for r in equity if in_this_week(r.get("entry_date", ""))]
    spend = sum(fnum(r.get("amount_usd", 0)) for r in wk_costs)
    equity_add = sum(fnum(r.get("amount_usd", 0)) for r in wk_equity)
    return spend, equity_add


def summarize_tasks():
    rows = read_csv(SPRINT_TASKS)
    if not rows:
        return 0, 0, 0, 0, "-"

    total = len(rows)
    done = sum(1 for r in rows if (r.get("status", "").strip().lower() in ["done", "completed"]))
    in_prog = sum(1 for r in rows if (r.get("status", "").strip().lower() in ["in progress", "active"]))
    blocked = sum(1 for r in rows if (r.get("status", "").strip().lower() == "blocked") )

    sprint_progress = {}
    for r in rows:
        sid = r.get("sprint_id", "UNKNOWN")
        sprint_progress.setdefault(sid, []).append(fnum(r.get("progress_pct", 0)))

    top = sorted(
        ((sid, (sum(vals) / len(vals) if vals else 0.0)) for sid, vals in sprint_progress.items()),
        key=lambda x: x[1],
        reverse=True,
    )
    top_sprint = f"{top[0][0]} ({top[0][1]:.0f}%)" if top else "-"
    return total, done, in_prog, blocked, top_sprint


def summarize_sessions():
    rows = read_csv(SESSION_LOG)
    wk = [r for r in rows if in_this_week(r.get("session_date", ""))]
    starts = sum(1 for r in wk if r.get("event", "").strip().lower() == "start")
    ends = sum(1 for r in wk if r.get("event", "").strip().lower() == "end")
    return len(wk), starts, ends


def summarize_additional_bucket():
    rows = read_csv(ADDITIONAL_BUCKET)
    pending = [r for r in rows if r.get("status", "").strip().lower() in ["later", "pending", "approved later"]]
    return len(rows), len(pending)


def summarize_reconciliation():
    equity_rows = read_csv(os.path.join(LIVE, "equity_ledger.csv"))
    cost_rows = read_csv(os.path.join(LIVE, "cost_log.csv"))
    total_inflow = sum(fnum(r.get("amount_usd", 0)) for r in equity_rows)
    total_spend = sum(fnum(r.get("amount_usd", 0)) for r in cost_rows)
    total_net = total_inflow - total_spend
    flagged = "FLAGGED" if total_net < 0 else "OK"
    return total_inflow, total_spend, total_net, flagged


def print_report():
    s_count, meters, water_avg, fuel = summarize_shifts()
    w_count, uptime_avg, w_issues = summarize_water()
    samp_count, sent, pending, avg_gt = summarize_samples()
    spend, equity_add = summarize_costs_equity()
    total_inflow, total_spend, total_net, recon_flag = summarize_reconciliation()
    t_total, t_done, t_prog, t_blocked, top_sprint = summarize_tasks()
    sess_total, sess_start, sess_end = summarize_sessions()
    add_total, add_pending = summarize_additional_bucket()

    print("=" * 72)
    print("E-ZIMBAMGODI WEEKLY STATUS (AUTO)")
    print(f"Date: {TODAY} | Week Start: {WEEK_START}")
    print("=" * 72)
    print("1) Sprint and Task Status")
    print(f"- Tasks Total: {t_total} | Done: {t_done} | In Progress: {t_prog} | Blocked: {t_blocked}")
    print(f"- Leading Sprint Progress: {top_sprint}")
    print()
    print("2) Operations This Week")
    print(f"- Shift Logs: {s_count} | Meters Advanced: {meters:.2f} m")
    print(f"- Water Avg: {water_avg:.2f} lpm | Pump Uptime Avg: {uptime_avg:.1f}% | Pump Issues: {w_issues}")
    print(f"- Fuel Used: {fuel:.2f} L")
    print()
    print("3) Sampling and Assays")
    print(f"- Samples Logged: {samp_count} | Sent to Lab: {sent} | Pending Assays: {pending}")
    print(f"- Avg Assay (if available): {avg_gt:.2f} g/t")
    print()
    print("4) Cash Snapshot")
    print(f"- Weekly Spend: USD {spend:.2f}")
    print(f"- Weekly Equity Added: USD {equity_add:.2f}")
    print(f"- Reconciliation Flag: {recon_flag}")
    print(f"- Recorded Inflow: USD {total_inflow:.2f}")
    print(f"- Recorded Spend: USD {total_spend:.2f}")
    print(f"- Net Recorded Flow: USD {total_net:.2f}")
    print()
    print("5) Session Control")
    print(f"- Session Events This Week: {sess_total} | Starts: {sess_start} | Ends: {sess_end}")
    print(f"- Additional To-Do Later Bucket: total {add_total}, pending {add_pending}")
    print()
    print("6) Quick Actions")
    print("- Close blocked tasks first.")
    print("- Move approved new tasks into sprint_tasks_live.csv.")
    print("- Move non-approved items to additional_todo_later.csv.")
    print("- Run tools/finance_reconcile.py to refresh the sponsor reconciliation flag.")
    print("=" * 72)


if __name__ == "__main__":
    print_report()
