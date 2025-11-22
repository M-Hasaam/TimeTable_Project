# Aprroved with only HTML


import os
import requests

# ======= CONFIG =======
BASE_URL = "https://docs.google.com/spreadsheets/d/1cmDXt7UTIKBVXBHhtZ0E4qMnJrRoexl2GmDFfTBl0Z4/preview/sheet?gid="
SHEETS = {
    "WELCOME": "1174567785",
    "MONDAY": "1882612924",
    "TUESDAY": "2029661410",
    "WEDNESDAY": "1634689132",
    "THURSDAY": "1622709969",
    "FRIDAY": "1783333514"
}
# ======================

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
