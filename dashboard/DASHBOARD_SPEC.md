# Dashboard Spec (Phase 1, Minimal)

## Purpose

Single-page view for daily mine control. Must be readable on phone.

## Blocks

1. Sprint Status

- Source: `sprints/SPRINTS_LIVE_TRACKER.md` and `sprints/sprint_tasks_live.csv`
- Show: Active sprint, progress, blocked tasks.

2. Shift Performance

- Source: `data/live/daily_shift_log.csv`
- Show: meters advanced (day/week), pump uptime, delays.

3. Water Risk

- Source: `data/live/water_log.csv`
- Show: water lpm trend, pump issue count.

4. Sampling and Assays

- Source: `data/live/sample_chain.csv`
- Show: samples sent, pending assays, average g/t (when available).

5. Cash and Costs

- Source: `data/live/cost_log.csv`, `data/live/equity_ledger.csv`
- Show: weekly spend, opex trend, family equity additions.

6. Compliance Alerts

- Source: `data/live/compliance_register.csv`
- Show: items expiring in 30 days.

## KPI Set (keep only these first)

- Daily meters advanced
- Water lpm (avg per shift)
- Pump uptime %
- Fuel liters/day
- Samples sent this week
- Assay turnaround days
- Weekly opex USD
- Blocked tasks count
