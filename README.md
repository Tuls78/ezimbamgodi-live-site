# e-zimbamgodi

Small-mine live execution workspace.

## Live App

- Live site: https://tuls78.github.io/ezimbamgodi-live-site/
- Quick guide page: https://tuls78.github.io/ezimbamgodi-live-site/app/quick_guide.html

This project is published with GitHub Pages and the root page redirects to the live dashboard.

## Start Here

1. Open `sprints/SPRINTS_LIVE_TRACKER.md`.
2. Update `sprints/sprint_tasks_live.csv` daily.
3. Enter field data in `data/live/*.csv` using `templates/*`.
4. Review `dashboard/DASHBOARD_SPEC.md` once per week.

## Zero-Admin Commands

1. Weekly one-page status:
   - `./run_weekly.sh`
   - This now runs WhatsApp import first, then weekly status.
2. Finance reconciliation flag:
   - `python3 tools/finance_reconcile.py`
3. Session start automation:
   - `python3 tools/session_manager.py start --sprint S1`
   - `python3 tools/session_manager.py start --sprint S2`
4. Session end automation:
   - `python3 tools/session_manager.py end --sprint S1 --summary "session work done" --insights "key insight" --decisions "decision" --status-change "status changes" --task-updates "S1-T1" --completed-on 2026-06-27`
   - `python3 tools/session_manager.py end --sprint S2 --summary "s2 prep done" --insights "heading targets fixed" --decisions "start variance tracking" --status-change "S2 prep in progress" --task-updates "S2-T0" --completed-on 2026-06-27`

## App Shell

- Open `app/index.html` for the compact role-based app shell.
- Roles are aligned for your requirement:
  - Owner: full access
  - AD/CD: input and edit data, no backend/code controls
  - Onsite team: input logs
  - Viewer: read only

## Simple Rule

If a field team member cannot update it in under 3 minutes, remove it.

## WhatsApp Import Pipeline (Zero-Cost)

Use exported WhatsApp `.txt` files as the weekly source of truth.

### Inbox Folder Convention

- Group chat (main source): `data/whatsapp_inbox/family-business/`
- Direct updates from CD: `data/whatsapp_inbox/direct/charles-dhewa/`
- Direct updates from AD: `data/whatsapp_inbox/direct/abel-dhewa/`

Place each chat export `.txt` file in the right folder. Keep original filenames.

### Import Behavior

- Script: `python3 tools/whatsapp_importer.py`
- Reads all WhatsApp export `.txt` files under `data/whatsapp_inbox/`
- Maps dated message items into:
  - `data/live/equity_ledger.csv`
  - `data/live/cost_log.csv`
  - `data/live/daily_shift_log.csv`
  - `data/live/water_log.csv` (when explicit water/pump metrics are present)
- Append-only, no overwrite of existing rows.
- Uses `data/import_state/processed_messages.csv` so reruns do not duplicate processed messages.
- Writes review queue for low-confidence auto-imports to `data/import_state/low_confidence_review.csv`.

### Low-Confidence Review Helper

- List pending rows:
  - `python3 tools/review_low_confidence.py list --status pending`
- Accept one row by message hash:
  - `python3 tools/review_low_confidence.py resolve --decision accepted --message-hash <hash> --note "confirmed from CD"`
- Reject one row by source line:
  - `python3 tools/review_low_confidence.py resolve --decision rejected --source-file data/whatsapp_inbox/family-business/WhatsApp Chat.txt --line-no 123 --note "not mine ops"`
- Bulk resolve all pending rows (use carefully):
  - `python3 tools/review_low_confidence.py resolve --decision accepted --all-pending --note "weekly batch review"`

Accepted or rejected rows are moved out of `pending` state by status update in `data/import_state/low_confidence_review.csv`.

## Live Dashboard Blocks in App

`app/index.html` now surfaces operational dashboard sections from CSVs:

- Progress and finance tracker (inflow vs spend, net, meters, coverage bar)
- Asset register and condition table from `data/live/asset_register.csv`
- Consumables stock levels from `data/live/consumables_stock.csv`
- Forecast block (weekly burn, runway, 30-day projection)
- Risk and mitigation tracker (auto risk flags with owners and actions)
- OHS snapshot (shifts logged, safety-note coverage, pump/water incident count, compliance expired)
- Project plan overview from `data/live/project_plan_overview.csv`
- Verified current shaft depth snapshot from `data/live/progress_snapshot.csv`
- Total shaft depth history from `data/live/shaft_depth_history.csv` (primary depth source)

Depth data rule:

- `daily_shift_log.csv -> meters_advanced` should be blank when no shift-advance measurement was taken.
- Cumulative shaft depth readings (e.g., 14m on 2024-11-16, 43.8m on 2025-10-26, 48m current) belong in `shaft_depth_history.csv`.

Keep these files updated weekly so forecast and condition signals stay useful.

### Weekly Automation

- `./run_weekly.sh` now does:
  1.  WhatsApp import
  2.  Weekly status summary

If there are no new messages, import adds zero rows and status still runs.

### Cron Example (Weekly Auto Run)

Run this on Linux to execute every Sunday at 18:00:

1. Open crontab:
   - `crontab -e`
2. Add:
   - `0 18 * * 0 cd /home/ncubencube/projects/ezimbamgodi/e-zimbamgodi && ./run_weekly.sh >> /home/ncubencube/projects/ezimbamgodi/e-zimbamgodi/data/import_state/weekly_cron.log 2>&1`

If there is no new WhatsApp export data in `data/whatsapp_inbox/`, the importer safely writes zero new rows.
