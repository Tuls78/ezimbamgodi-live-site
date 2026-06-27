# Ingestion Workflow (Phase 1)

## Simple Flow

1. Field team fills templates once per shift/day.
2. Sekuru Jr updates files in `data/live/`.
3. Weekly, You copy weekly plan and challenge templates into current sprint folder.
4. Dashboard reads CSV files directly.
5. Weekly, WhatsApp exports are dropped into `data/whatsapp_inbox/` and auto-imported.

## File Map

- Shift data: `data/live/daily_shift_log.csv`
- Water data: `data/live/water_log.csv`
- Samples: `data/live/sample_chain.csv`
- Costs: `data/live/cost_log.csv`
- Equity: `data/live/equity_ledger.csv`
- Asset register: `data/live/asset_register.csv`
- Consumables stock: `data/live/consumables_stock.csv`
- Compliance: `data/live/compliance_register.csv`
- Sprint tasks: `sprints/sprint_tasks_live.csv`

## Update Rhythm

- Shift logs: daily
- Water logs: each shift
- Cost logs: daily
- Sample chain: per sample dispatch
- Sprint tasks: daily
- Plan/challenge docs: weekly
- WhatsApp export import: weekly (append-only)

## Data Quality Rules

- No blank dates.
- Use same owner names every time.
- Do not change column headers.
- One row per real event.

## WhatsApp Weekly Import (Family Group + CD + AD)

Primary communication source is the family business group chat. Additional updates may come from CD and AD direct chats.

Folder convention:

- `data/whatsapp_inbox/family-business/`
- `data/whatsapp_inbox/direct/charles-dhewa/`
- `data/whatsapp_inbox/direct/abel-dhewa/`

Importer script:

- `tools/whatsapp_importer.py`

Current routing (rule-based):

- funding/contribution messages with amounts -> `data/live/equity_ledger.csv`
- purchase/cost messages with amounts -> `data/live/cost_log.csv`
- field status/pump/water progress notes -> `data/live/daily_shift_log.csv`
- explicit water/pump metrics (e.g. `lpm`, pump start/end time, uptime %) -> `data/live/water_log.csv`
- low-confidence auto-imported rows -> `data/import_state/low_confidence_review.csv` (human confirmation queue)

Low-confidence review helper:

- `python3 tools/review_low_confidence.py list --status pending`
- `python3 tools/review_low_confidence.py resolve --decision accepted --message-hash <hash> --note "confirmed"`
- `python3 tools/review_low_confidence.py resolve --decision rejected --message-hash <hash> --note "non-operational chat"`

Rows marked accepted/rejected are no longer pending.

Safety and idempotency:

- Importer appends only, never truncates or overwrites live logs.
- Processed message fingerprints are stored in `data/import_state/processed_messages.csv`.
- Re-running importer on the same files does not create duplicates.

## Weekly Automation (Cron Example)

Use cron for low-admin weekly execution:

1. `crontab -e`
2. Add:
   - `0 18 * * 0 cd /home/ncubencube/projects/ezimbamgodi/e-zimbamgodi && ./run_weekly.sh >> /home/ncubencube/projects/ezimbamgodi/e-zimbamgodi/data/import_state/weekly_cron.log 2>&1`

No new exports means no new imports; weekly status still runs.
