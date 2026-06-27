#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/whatsapp_importer.py
python3 tools/weekly_status.py
