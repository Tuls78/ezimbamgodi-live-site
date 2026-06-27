#!/usr/bin/env python3
import csv
import hashlib
import os
import re
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE_DIR = os.path.join(ROOT, "data", "live")
INBOX_DIR = os.path.join(ROOT, "data", "whatsapp_inbox")
STATE_FILE = os.path.join(ROOT, "data", "import_state", "processed_messages.csv")
LOW_CONFIDENCE_FILE = os.path.join(ROOT, "data", "import_state", "low_confidence_review.csv")

ROUTES = {
    "equity": os.path.join(LIVE_DIR, "equity_ledger.csv"),
    "cost": os.path.join(LIVE_DIR, "cost_log.csv"),
    "shift": os.path.join(LIVE_DIR, "daily_shift_log.csv"),
    "water": os.path.join(LIVE_DIR, "water_log.csv"),
}

WA_LINE_RE = re.compile(r"^(\d{2})/(\d{2})/(\d{4}),\s+(\d{2}):(\d{2})\s+-\s+([^:]+):\s*(.*)$")
AMOUNT_RE = re.compile(r"(?i)(?:US\$|USD|\$)\s*([0-9][0-9,]*(?:\.[0-9]{1,2})?)")
LPM_RE = re.compile(r"(?i)\b([0-9]+(?:\.[0-9]+)?)\s*(?:lpm|l/min|lit(?:er|re)?s?\s*/\s*min)\b")
UPTIME_RE = re.compile(r"(?i)\b([0-9]{1,3}(?:\.[0-9]+)?)\s*%\b")
TIME_RANGE_RE = re.compile(r"(?i)\b([0-2]?\d[:.][0-5]\d)\s*(?:-|to|until)\s*([0-2]?\d[:.][0-5]\d)\b")
PUMP_RATING_RE = re.compile(r"(?i)\b([0-9]+(?:\.[0-9]+)?)\s*(hp|kw)\s*pump\b")
PUMP_RATING_ALT_RE = re.compile(r"(?i)\bpump\s*([0-9]+(?:\.[0-9]+)?)\s*(hp|kw)\b")

CONTRIB_HINTS = ["received", "sent", "contribution", "funding", "capital", "support", "injection"]
COST_HINTS = ["bought", "purchase", "diesel", "pump", "compressor", "food", "timber", "explosive", "consumable", "quote"]
SHIFT_HINTS = ["pump", "water", "meters", "metres", "shaft", "blast", "jackpot", "running", "not working", "changed"]
UNCERTAIN_HINTS = ["maybe", "can get", "to be confirmed", "estimate", "about", "approx", "around", "quote"]


def ensure_csv_with_header(path, headers):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(headers)


def ensure_state_file():
    ensure_csv_with_header(
        STATE_FILE,
        ["source_file", "line_no", "message_hash", "processed_on", "route"],
    )
    ensure_csv_with_header(
        LOW_CONFIDENCE_FILE,
        [
            "review_date",
            "source_file",
            "line_no",
            "message_hash",
            "route",
            "confidence",
            "reason",
            "suggested_target_file",
            "message_excerpt",
            "status",
            "resolved_on",
            "review_note",
        ],
    )


def read_processed_hashes():
    ensure_state_file()
    out = set()
    with open(STATE_FILE, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            h = (row.get("message_hash") or "").strip()
            if h:
                out.add(h)
    return out


def append_processed(rows):
    if not rows:
        return
    with open(STATE_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for r in rows:
            writer.writerow(r)


def read_rows(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def append_unique(path, headers, rows, dedupe_key):
    if not rows:
        return 0
    existing = read_rows(path)
    seen = {dedupe_key(r) for r in existing}
    to_add = [r for r in rows if dedupe_key(r) not in seen]
    if not to_add:
        return 0
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        for r in to_add:
            writer.writerow(r)
    return len(to_add)


def parse_date(day, month, year):
    return f"{year}-{month}-{day}"


def normalize_clock(value):
    if not value:
        return ""
    v = value.replace(".", ":")
    if len(v) == 4:
        v = f"0{v}"
    return v


def extract_amount(text):
    m = AMOUNT_RE.search(text)
    if not m:
        return 0.0
    raw = m.group(1).replace(",", "")
    try:
        return float(raw)
    except Exception:
        return 0.0


def stable_hash(source_file, line_no, date_iso, sender, text):
    key = f"{source_file}|{line_no}|{date_iso}|{sender.strip()}|{text.strip()}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def extract_water_metrics(text):
    low = text.lower()
    lpm_match = LPM_RE.search(text)
    time_match = TIME_RANGE_RE.search(text) if "pump" in low else None
    uptime_match = UPTIME_RE.search(text) if ("uptime" in low or "pump" in low or "running" in low) else None

    lpm = float(lpm_match.group(1)) if lpm_match else 0.0
    start_time = normalize_clock(time_match.group(1)) if time_match else ""
    end_time = normalize_clock(time_match.group(2)) if time_match else ""
    uptime = float(uptime_match.group(1)) if uptime_match else 0.0

    pump_name = ""
    p = PUMP_RATING_RE.search(text) or PUMP_RATING_ALT_RE.search(text)
    if p:
        pump_name = f"{p.group(1)}{p.group(2).upper()} pump"

    explicit = bool(lpm_match or time_match or ("water" in low and uptime_match))
    return {
        "explicit": explicit,
        "water_lpm": lpm,
        "start_time": start_time,
        "end_time": end_time,
        "uptime_pct": uptime,
        "pump_name": pump_name,
    }


def infer_route(text):
    low = text.lower()

    water = extract_water_metrics(text)
    if water["explicit"]:
        metric_count = sum(
            [
                1 if water["water_lpm"] > 0 else 0,
                1 if water["start_time"] and water["end_time"] else 0,
                1 if water["uptime_pct"] > 0 else 0,
            ]
        )
        confidence = "high" if metric_count >= 2 else "medium"
        return "water", confidence, "explicit water/pump metrics detected", water

    if any(k in low for k in CONTRIB_HINTS) and AMOUNT_RE.search(text):
        confidence = "low" if any(k in low for k in UNCERTAIN_HINTS) else "medium"
        return "equity", confidence, "contribution hint with amount", water
    if any(k in low for k in COST_HINTS) and AMOUNT_RE.search(text):
        confidence = "low" if any(k in low for k in UNCERTAIN_HINTS) else "medium"
        return "cost", confidence, "cost hint with amount", water
    if any(k in low for k in SHIFT_HINTS):
        return "shift", "low", "qualitative shift update only", water
    return None, None, None, water


def clean_sender(sender):
    s = sender.strip()
    if "abel" in s.lower():
        return "Abel"
    if "charles" in s.lower() or "dhewa" in s.lower():
        return "Charles Dhewa"
    return s


def parse_whatsapp_file(path, processed_hashes):
    equity_rows = []
    cost_rows = []
    shift_rows = []
    water_rows = []
    low_confidence_rows = []
    processed_to_append = []

    rel_source = os.path.relpath(path, ROOT)
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for idx, line in enumerate(f, start=1):
            line = line.rstrip("\n")
            m = WA_LINE_RE.match(line)
            if not m:
                continue

            day, month, year, _hh, _mm, sender, text = m.groups()
            date_iso = parse_date(day, month, year)
            sender_clean = clean_sender(sender)
            h = stable_hash(rel_source, idx, date_iso, sender_clean, text)
            if h in processed_hashes:
                continue

            route, confidence, reason, water_metrics = infer_route(text)
            if not route:
                continue

            reference = f"{os.path.basename(path)}:{idx}"
            amount = extract_amount(text)

            if route == "equity":
                equity_rows.append(
                    {
                        "entry_date": date_iso,
                        "contributor": sender_clean,
                        "contribution_type": "whatsapp update",
                        "amount_usd": f"{amount:.2f}",
                        "reference": reference,
                        "notes": text[:200],
                    }
                )

            elif route == "cost":
                is_opex = "Yes" if any(k in text.lower() for k in ["diesel", "food", "consumable", "fuel"]) else "No"
                cost_rows.append(
                    {
                        "cost_date": date_iso,
                        "category": "opex" if is_opex == "Yes" else "capex",
                        "description": text[:80],
                        "amount_usd": f"{amount:.2f}",
                        "paid_by": sender_clean,
                        "is_opex": is_opex,
                        "reference": reference,
                        "notes": "Auto-imported from WhatsApp export.",
                    }
                )

            elif route == "shift":
                shift_rows.append(
                    {
                        "log_date": date_iso,
                        "shift_name": "WhatsApp field update",
                        "supervisor": sender_clean,
                        "meters_advanced": "",
                        "water_lpm": "0",
                        "pump_uptime_pct": "0",
                        "fuel_liters": "0",
                        "ore_tonnes": "0",
                        "waste_tonnes": "0",
                        "delays": text[:120],
                        "safety_notes": "Auto-imported from WhatsApp field update.",
                        "next_shift_priority": "Review update and capture measured values next shift.",
                    }
                )

            elif route == "water":
                water_rows.append(
                    {
                        "log_date": date_iso,
                        "shift_name": "WhatsApp water/pump update",
                        "pump_name": water_metrics.get("pump_name") or "Unknown",
                        "start_time": water_metrics.get("start_time", ""),
                        "end_time": water_metrics.get("end_time", ""),
                        "water_lpm": f"{water_metrics.get('water_lpm', 0.0):.2f}",
                        "uptime_pct": f"{water_metrics.get('uptime_pct', 0.0):.1f}",
                        "issues": text[:120],
                        "action_taken": "Confirm metrics with next measured water sheet.",
                    }
                )

            if confidence == "low":
                low_confidence_rows.append(
                    {
                        "review_date": datetime.now().strftime("%Y-%m-%d"),
                        "source_file": rel_source,
                        "line_no": str(idx),
                        "message_hash": h,
                        "route": route,
                        "confidence": confidence,
                        "reason": reason or "needs review",
                        "suggested_target_file": os.path.relpath(ROUTES[route], ROOT),
                        "message_excerpt": text[:240],
                        "status": "pending",
                    }
                )

            processed_to_append.append([
                rel_source,
                str(idx),
                h,
                datetime.now().strftime("%Y-%m-%d"),
                route,
            ])

    return equity_rows, cost_rows, shift_rows, water_rows, low_confidence_rows, processed_to_append


def discover_input_files():
    out = []
    if not os.path.exists(INBOX_DIR):
        return out
    for root, _dirs, files in os.walk(INBOX_DIR):
        for name in files:
            if name.lower().endswith(".txt"):
                out.append(os.path.join(root, name))
    return sorted(out)


def run_import():
    processed = read_processed_hashes()
    all_equity = []
    all_cost = []
    all_shift = []
    all_water = []
    all_low_confidence = []
    state_rows = []

    files = discover_input_files()
    for path in files:
        equity, cost, shift, water, low_conf, state = parse_whatsapp_file(path, processed)
        all_equity.extend(equity)
        all_cost.extend(cost)
        all_shift.extend(shift)
        all_water.extend(water)
        all_low_confidence.extend(low_conf)
        state_rows.extend(state)

    equity_headers = ["entry_date", "contributor", "contribution_type", "amount_usd", "reference", "notes"]
    cost_headers = ["cost_date", "category", "description", "amount_usd", "paid_by", "is_opex", "reference", "notes"]
    shift_headers = [
        "log_date", "shift_name", "supervisor", "meters_advanced", "water_lpm", "pump_uptime_pct",
        "fuel_liters", "ore_tonnes", "waste_tonnes", "delays", "safety_notes", "next_shift_priority"
    ]
    water_headers = [
        "log_date",
        "shift_name",
        "pump_name",
        "start_time",
        "end_time",
        "water_lpm",
        "uptime_pct",
        "issues",
        "action_taken",
    ]
    low_conf_headers = [
        "review_date",
        "source_file",
        "line_no",
        "message_hash",
        "route",
        "confidence",
        "reason",
        "suggested_target_file",
        "message_excerpt",
        "status",
        "resolved_on",
        "review_note",
    ]

    eq_added = append_unique(
        ROUTES["equity"],
        equity_headers,
        all_equity,
        lambda r: (r.get("entry_date", ""), r.get("contributor", ""), r.get("amount_usd", ""), r.get("reference", "")),
    )
    cost_added = append_unique(
        ROUTES["cost"],
        cost_headers,
        all_cost,
        lambda r: (r.get("cost_date", ""), r.get("paid_by", ""), r.get("amount_usd", ""), r.get("reference", "")),
    )
    shift_added = append_unique(
        ROUTES["shift"],
        shift_headers,
        all_shift,
        lambda r: (r.get("log_date", ""), r.get("supervisor", ""), r.get("delays", ""), r.get("reference", "")),
    )
    water_added = append_unique(
        ROUTES["water"],
        water_headers,
        all_water,
        lambda r: (
            r.get("log_date", ""),
            r.get("pump_name", ""),
            r.get("start_time", ""),
            r.get("end_time", ""),
            r.get("water_lpm", ""),
            r.get("issues", ""),
        ),
    )
    low_conf_added = append_unique(
        LOW_CONFIDENCE_FILE,
        low_conf_headers,
        all_low_confidence,
        lambda r: r.get("message_hash", ""),
    )

    append_processed(state_rows)

    print("WhatsApp Import Summary")
    print(f"- Input files scanned: {len(files)}")
    print(f"- Added to equity_ledger.csv: {eq_added}")
    print(f"- Added to cost_log.csv: {cost_added}")
    print(f"- Added to daily_shift_log.csv: {shift_added}")
    print(f"- Added to water_log.csv: {water_added}")
    print(f"- Added to low_confidence_review.csv: {low_conf_added}")
    print(f"- Processed message markers appended: {len(state_rows)}")


if __name__ == "__main__":
    run_import()
