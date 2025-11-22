import os
import json
import requests

USE_LOCAL = True

LOCAL_CONFIG = {
    "base": "https://docs.google.com/spreadsheets/d/1cmDXt7UTIKBVXBHhtZ0E4qMnJrRoexl2GmDFfTBl0Z4/preview/sheet?gid=",
    "sheets": {
        "WELCOME": "1174567785",
        "MONDAY": "1882612924",
        "TUESDAY": "2029661410",
        "WEDNESDAY": "1634689132",
        "THURSDAY": "1622709969",
        "FRIDAY": "1783333514"
    }
}

LINKS_API = "https://timetable-server-gxld.onrender.com/api/links"

if USE_LOCAL:
    print("📄 Loading configuration from LOCAL embedded JSON...")
    config = LOCAL_CONFIG
else:
    print("🌍 Fetching configuration from SERVER...")
    raw = requests.get(LINKS_API).json()

    if isinstance(raw, list):
        raw = raw[0]

    config = {
        "base": raw["BASE_URL"],
        "sheets": raw["SHEETS"]
    }

BASE_URL = config["base"]
SHEETS = config["sheets"]


for name, gid in SHEETS.items():
    SHEET_URL = f"{BASE_URL}{gid}"
    OUT_HTML = f"{name}.html"

    print(f"📥 Fetching: {SHEET_URL}")
    resp = requests.get(SHEET_URL)
    resp.raise_for_status()

    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(resp.text)

    print(f"✅ Saved: {OUT_HTML}")

print("\n🎉 All sheets downloaded successfully!")
