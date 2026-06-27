-- Minimal Phase 1 schema (SQLite/Postgres friendly)

CREATE TABLE IF NOT EXISTS shifts_log (
  id INTEGER PRIMARY KEY,
  log_date TEXT NOT NULL,
  shift_name TEXT NOT NULL,
  supervisor TEXT,
  meters_advanced REAL DEFAULT 0,
  water_lpm REAL DEFAULT 0,
  pump_uptime_pct REAL DEFAULT 0,
  fuel_liters REAL DEFAULT 0,
  delays TEXT,
  safety_notes TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS samples (
  id INTEGER PRIMARY KEY,
  sample_id TEXT UNIQUE NOT NULL,
  sample_date TEXT NOT NULL,
  location_tag TEXT NOT NULL,
  sample_type TEXT NOT NULL,
  collected_by TEXT,
  sent_to_lab_date TEXT,
  assay_result_gt REAL,
  qaqc_flag TEXT,
  notes TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS costs (
  id INTEGER PRIMARY KEY,
  cost_date TEXT NOT NULL,
  category TEXT NOT NULL,
  description TEXT,
  amount_usd REAL NOT NULL,
  paid_by TEXT,
  is_opex INTEGER DEFAULT 1,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS equity_ledger (
  id INTEGER PRIMARY KEY,
  entry_date TEXT NOT NULL,
  contributor TEXT NOT NULL,
  contribution_type TEXT NOT NULL,
  amount_usd REAL NOT NULL,
  reference TEXT,
  notes TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS compliance_register (
  id INTEGER PRIMARY KEY,
  item_name TEXT NOT NULL,
  owner_name TEXT NOT NULL,
  expiry_date TEXT NOT NULL,
  status TEXT NOT NULL,
  next_action TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
