# Sprints Live Tracker

Owner: You  
Update rhythm: Daily quick update, weekly sprint review

## How To Keep This Live

- Set sprint `Status` to: `Planned`, `Active`, `Blocked`, `Done`.
- Update `Progress %` and `Last Update` daily.
- Track real tasks/subtasks in `sprint_tasks_live.csv`.
- Do not add extra docs unless needed for decision-making.

## Session Automation (Start and End)

Use this every session with no extra admin.

### Session Start (mandatory)

1. Run weekly auto-summary:
   - `./run_weekly.sh`
   - or `python3 tools/session_manager.py start --sprint S1`
2. Review `sprint_tasks_live.csv` for:
   - blocked tasks
   - newly requested tasks
   - candidate new sprint items
3. Classify new items:
   - approved now: add to `sprint_tasks_live.csv`
   - approved later or not yet approved: add to `additional_todo_later.csv`
4. Log session start in `session_log.csv` with date and active sprint.

### Session End (mandatory)

1. Update completed work in `sprint_tasks_live.csv`:
   - status
   - progress_pct
   - last_update
   - notes
2. Update sprint board progress and last update date in this tracker.
3. Log session end in `session_log.csv` including:
   - work done summary
   - key insights
   - decisions taken
   - status changes
   - task updates completed
   - completed_on date where applicable
4. Use one command for end update:
   - `python3 tools/session_manager.py end --sprint S1 --summary "session work done" --insights "key insight" --decisions "decision" --status-change "status changes" --task-updates "S1-T1,S1-T2" --completed-on 2026-06-27`

### Completion Date Rule

- Always record task completion date in `sprint_tasks_live.csv` `completed_on`.
- If a task runs over multiple sessions, keep updating `last_update` each session.
- When done, add final completion date in session end entry (`completed_on`).

## Sprint Board

| Sprint | Window   | Goal                                                   | Status  | Progress % | Owner            | Last Update |
| ------ | -------- | ------------------------------------------------------ | ------- | ---------: | ---------------- | ----------- |
| S1     | Week 1-2 | Stabilize site controls + stand up live logs           | Active  |          0 | You + Sekuru Snr | 2026-06-27  |
| S2     | Week 3-4 | Reach target intercept safely + validate grade trend   | Active  |          3 | Sekuru Snr       | 2026-06-27  |
| S3     | Week 5-6 | Bulk sample + first formal sale cycle                  | Planned |          0 | AD/CD            | 2026-06-27  |
| S4     | Week 7-8 | Lock weekly operating rhythm + reduce family cash burn | Planned |          0 | You              | 2026-06-27  |

## Sprint Exit Gates

- S1: Water baseline live, daily logs live, sampling chain live.
- S2: Ore intercept confirmed, assay trend usable for decisions.
- S3: Bulk sample reconciled, first sale completed.
- S4: Weekly plan-to-actual control working, routine opex mostly self-funded.

## Current Focus (S1)

1. Dewatering baseline and standby readiness.
2. Daily shift logging (meters, water, fuel, delays).
3. Sampling register + chain-of-custody.
4. Weekly plan and adversarial challenge cycle started.

## Next Sprint Queue (S2)

1. Lock heading targets and blast boundary before first S2 shift.
2. Start daily meter variance alerts tied to crosscut target.
3. Run sample batching every 2 days and publish rolling trend.
4. Trigger challenge review if two assay cycles weaken in sequence.

## Automation Files

- `tools/weekly_status.py`
- `tools/session_manager.py`
- `run_weekly.sh`
- `sprints/session_log.csv`
- `sprints/additional_todo_later.csv`
