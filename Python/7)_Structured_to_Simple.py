import json
from pathlib import Path
from datetime import datetime, timezone
import pytz

INPUT = Path("6)_TimeTable_Structured.json")
OUTPUT = Path("7)_Structured_Simple.json")

# Allowed course codes for BS/MS
VALID_COURSES = {"AI", "CY", "CS", "SE", "DS"}


# -------------------------------------
# Convert detailed class item → simple
# -------------------------------------
def clean_class_entry(node):
    if not isinstance(node, dict):
        return None

    time = node.get("time")
    classes = node.get("classes", [])
    if not time or not classes:
        return None

    # Extract time fields
    start = time.get("start", {})
    end = time.get("end", {})

    s_text = start.get("text")
    s_ampm = start.get("AM_PM")
    e_text = end.get("text")
    e_ampm = end.get("AM_PM")

    if not s_text or not e_text or not s_ampm or not e_ampm:
        return None

    result_list = []

    for cls in classes:
        name = cls.get("name")
        ctype = cls.get("type")

        if not name or not ctype:
            continue

        sub_section = cls.get("sub_Section")
        location = cls.get("location")
        info = cls.get("info", [])

        # Prepare clean entry
        entry = {
            "start": f"{s_text} {s_ampm}",
            "end": f"{e_text} {e_ampm}",
            "name": name,
            "type": ctype,
            "sub_Section": sub_section,
            "info": info
        }

        # Add location only if valid
        if location not in [None, "null", ""]:
            entry["location"] = location

        result_list.append(entry)

    return result_list if result_list else None


# -------------------------------------
# Recursively clean nested structure
# -------------------------------------
def deep_clean(node):
    if isinstance(node, list):
        out = []
        for item in node:
            cleaned = clean_class_entry(item)
            if cleaned:
                out.extend(cleaned)
        return out if out else None

    if isinstance(node, dict):
        new_obj = {}
        for k, v in node.items():
            cleaned = deep_clean(v)
            if cleaned:
                new_obj[k] = cleaned

        return new_obj if new_obj else None

    return None


# -------------------------------------
# MAIN PROCESSING
# -------------------------------------
with open(INPUT, "r", encoding="utf-8") as f:
    data = json.load(f)

final_output = {}

# --- Add Update Block ---
utc_now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
pkt_now = datetime.now(pytz.timezone("Asia/Karachi")).strftime("%Y-%m-%d %I:%M:%S %p PKT")

final_output["Update"] = {
    "status": "success",
    "message": "Timetable extraction completed successfully.",
    "last_updated_utc": utc_now,
    "local_time_pkt": pkt_now
}

# --- Process main blocks ---
for key, val in data.items():
    if key == "Update":
        continue

    # Only keep VALID courses inside BS & MS
    if key in ["BS", "MS"]:
        filtered = {
            course: val.get(course)
            for course in VALID_COURSES
            if course in val and val.get(course)
        }

        cleaned_group = {}
        for course_key, course_val in filtered.items():
            cleaned_val = deep_clean(course_val)
            if cleaned_val:
                cleaned_group[course_key] = cleaned_val

        if cleaned_group:
            final_output[key] = cleaned_group

    else:
        # For PHD and Other – clean fully
        cleaned = deep_clean(val)
        if cleaned:
            final_output[key] = cleaned

# --- Save output ---
with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(final_output, f, indent=2, ensure_ascii=False)

print("✅ Saved clean simplified timetable to", OUTPUT)
