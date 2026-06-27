# Finance Dashboard Summary

Chat-derived rows are now reconciled into a monthly sponsor view. Amounts below reflect the recorded WhatsApp trail already written into the live CSVs, not an audited bank balance.

## Monthly Dashboard

| Month   | Status     | Sponsor Inflow (USD) | Project Spend (USD) | Net Recorded Flow (USD) | Main Story                                                         |
| ------- | ---------- | -------------------: | ------------------: | ----------------------: | ------------------------------------------------------------------ |
| 2024-10 | 🔴 FLAGGED |             5,000.00 |            6,620.50 |               -1,620.50 | Launch funding, first equipment buys, pump and consumables setup   |
| 2024-11 | 🔴 FLAGGED |                 0.00 |            1,890.00 |               -1,890.00 | Timbering, food, diesel, lighting, belts, and survey support       |
| 2024-12 | 🔴 FLAGGED |               400.00 |            1,092.00 |                 -692.00 | Pump support, consumables, and rising water pressure               |
| 2025-01 | 🔴 FLAGGED |                 0.00 |              791.00 |                 -791.00 | Ignition code, diesel, food, rope, and fuel handling               |
| 2025-02 | 🟢 OK      |               510.00 |              150.00 |                  360.00 | Small support inflows and fuel top-up                              |
| 2025-03 | 🔴 FLAGGED |               360.00 |            4,429.34 |               -4,069.34 | Major expense reconciliation and project running costs             |
| 2025-04 | 🟢 OK      |             1,250.00 |              843.00 |                  407.00 | Additional project injections and maintenance/logistics            |
| 2025-09 | 🟢 OK      |               900.00 |              900.00 |                    0.00 | Fresh support matched by repair/spend load                         |
| 2025-10 | 🔴 FLAGGED |               620.00 |              735.00 |                 -115.00 | Pump replacement, safety emphasis, and cable/explosive support     |
| 2025-11 | 🟢 OK      |               780.00 |              769.50 |                   10.50 | Pump servicing, diesel support, cable, transport, and repair parts |

Legend: 🔴 FLAGGED = recorded spend exceeds inflow for the month. 🟢 OK = month does not exceed inflow.

## Sponsor Summary

- Total recorded sponsor/investor inflow: US$9,820.00
- Total recorded project spend: US$18,220.34
- Net recorded flow: -US$8,400.34
- Main spend drivers: equipment, pump support, diesel, explosives, timbering, cables, and ongoing repairs
- Main operating risk: repeated water/pump stress pushing up recurring cash need
- Pattern observed: the project keeps moving from one funding top-up to the next, with spend concentrated on keeping the shaft working rather than on one-off capex only

## Automated Reconciliation Flag

- Status: FLAGGED
- Why: recorded spend is higher than recorded inflow in the live ledger view.
- Current net recorded flow: -US$8,400.34
- Generated report: [data/live/finance_reconciliation_report.md](data/live/finance_reconciliation_report.md)
- Rule: flag any month where spend exceeds inflow, or where the overall recorded net is negative.

## Simple Sponsor Readout

- What has been funded: startup equipment, pump recovery, consumables, fuel, and service runs
- What keeps costing money: water control, pump failures, transport, and explosives/consumables
- What sponsors should expect next: more support for pump reliability, pipe/cable changes, and weekly running cash
- What the numbers say: the project is active, capital-hungry, and still in a support-and-repair phase rather than a stable self-funding phase

## Live Log Linkage

- [data/live/equity_ledger.csv](data/live/equity_ledger.csv)
- [data/live/cost_log.csv](data/live/cost_log.csv)
- [data/live/daily_shift_log.csv](data/live/daily_shift_log.csv)
