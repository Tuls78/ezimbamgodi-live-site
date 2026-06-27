# Customization Notes (Calendar -> Ezimbamgodi)

Source reference inspected:

- C:/Users/ncube/Desktop/afm-galway-2026-ecal/index.html

What was carried over:

- Single-page app style (simple to open and use).
- Mobile-first layout and sticky header.
- Compact card blocks instead of heavy forms.
- Quick action controls for daily use.

What was changed for mine operations:

- Role-based access behavior:
  - Owner full control
  - AD/CD input and edit data only
  - Onsite input-only
  - Viewer read-only
- Sprint/task control panel added.
- Field input panel added for meters/water/notes.
- Session governance aligned to sprint tracker automation.

Next app hardening step (when approved):

- Add Supabase Auth and enforce roles server-side.
- Keep same UI and connect to live CSV/API pipeline.
