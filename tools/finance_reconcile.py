#!/usr/bin/env python3
import csv
import os
from collections import defaultdict
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = os.path.join(ROOT, "data", "live")
EQUITY = os.path.join(LIVE, "equity_ledger.csv")
COSTS = os.path.join(LIVE, "cost_log.csv")
REPORT = os.path.join(LIVE, "finance_reconciliation_report.md")


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def month_key(date_str):
    if not date_str:
        return "UNKNOWN"
    try:
        return datetime.strptime(date_str.strip(), "%Y-%m-%d").strftime("%Y-%m")
    except Exception:
        return "UNKNOWN"


def fnum(value):
    try:
        return float(value or 0)
    except Exception:
        return 0.0


def analyze():
    equity_rows = read_csv(EQUITY)
    cost_rows = read_csv(COSTS)

    inflow_by_month = defaultdict(float)
    spend_by_month = defaultdict(float)

    for row in equity_rows:
        inflow_by_month[month_key(row.get("entry_date", ""))] += fnum(row.get("amount_usd", 0))

    for row in cost_rows:
        spend_by_month[month_key(row.get("cost_date", ""))] += fnum(row.get("amount_usd", 0))

    months = sorted(set(inflow_by_month) | set(spend_by_month))
    monthly_rows = []
    for month in months:
        inflow = inflow_by_month.get(month, 0.0)
        spend = spend_by_month.get(month, 0.0)
        net = inflow - spend
        status = "OK" if net >= 0 else "FLAGGED"
        monthly_rows.append(
            {
                "month": month,
                "inflow": inflow,
                "spend": spend,
                "net": net,
                "status": status,
            }
        )

    total_inflow = sum(inflow_by_month.values())
    total_spend = sum(spend_by_month.values())
    total_net = total_inflow - total_spend
    overall_status = "OK" if total_net >= 0 else "FLAGGED"
    flagged_months = [row["month"] for row in monthly_rows if row["status"] == "FLAGGED"]

    return {
        "generated": str(datetime.now().date()),
        "total_inflow": total_inflow,
        "total_spend": total_spend,
        "total_net": total_net,
        "overall_status": overall_status,
        "flagged_months": flagged_months,
        "monthly_rows": monthly_rows,
    }


def write_report(summary):
    flagged_months = ", ".join(summary["flagged_months"]) if summary["flagged_months"] else "None"
    lines = [
        "# Finance Reconciliation Report",
        "",
        f"Generated: {summary['generated']}",
        f"Status: {summary['overall_status']}",
        "",
        "## Totals",
        f"- Recorded inflow: US${summary['total_inflow']:.2f}",
        f"- Recorded spend: US${summary['total_spend']:.2f}",
        f"- Net recorded flow: US${summary['total_net']:.2f}",
        f"- Flagged months: {flagged_months}",
        "",
        "## Flag Rule",
        "- Flag when recorded spend exceeds recorded inflow for a month or overall net flow is negative.",
        "",
        "## Monthly Check",
        "| Month | Status | Inflow (USD) | Spend (USD) | Net (USD) |",
        "| --- | --- | ---: | ---: | ---: |",
    ]

    for row in summary["monthly_rows"]:
        badge = "🔴 FLAGGED" if row["status"] == "FLAGGED" else "🟢 OK"
        lines.append(
            f"| {row['month']} | {badge} | {row['inflow']:.2f} | {row['spend']:.2f} | {row['net']:.2f} |"
        )

    lines += [
        "",
        "## Immediate Action",
        "- Review the flagged months before presenting sponsor figures as balanced.",
        "- Treat the recorded flows as support-and-spend history, not as a reconciled cash balance.",
    ]

    with open(REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    summary = analyze()
    write_report(summary)
    print(f"Status: {summary['overall_status']}")
    print(f"Recorded inflow: US${summary['total_inflow']:.2f}")
    print(f"Recorded spend: US${summary['total_spend']:.2f}")
    print(f"Net recorded flow: US${summary['total_net']:.2f}")
    print(f"Flagged months: {', '.join(summary['flagged_months']) if summary['flagged_months'] else 'None'}")


if __name__ == "__main__":
    main()