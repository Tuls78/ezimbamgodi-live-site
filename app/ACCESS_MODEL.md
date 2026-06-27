# App Access Model (Ezimbamgodi)

## Roles

- Owner (You): full access (all data, all edits, sprint control, approvals).
- AD/CD (Finance): input and edit operational/finance/compliance data, no backend/code controls.
- Onsite Team (Sekuru Snr/Jr + crew): input-only for field logs and updates.
- Viewer (Family stakeholders): read-only dashboard.

## Permission Rules

- No role except Owner can access code/backend settings.
- AD/CD can edit existing data rows but not app settings.
- Onsite team can create new rows, can only edit same-day entries.
- New sprint creation requires Owner approval.
- New tasks without approval go to Additional To-Do Later bucket.

## Session Governance

At start:

- run weekly status
- triage new tasks
- log session start

At end:

- update tasks and sprint status
- log insights and decisions
- log completion dates
