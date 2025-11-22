import json
import re
from pathlib import Path
from datetime import datetime, timezone
import pytz  # pip install pytz

# === Utility Functions ===

def parse_time_to_minutes(time_str, am_pm):
    """Convert hh:mm AM/PM to minutes past midnight."""
    try:
        hours, minutes = map(int, time_str.split(":"))
        am_pm = (am_pm or "AM").upper()
        if am_pm == "PM" and hours != 12:
            hours += 12
        if am_pm == "AM" and hours == 12:
            hours = 0
        return hours * 60 + minutes
    except Exception:
        return None


def minutes_to_am_pm(minutes):
    """Convert minutes past midnight to AM/PM."""
    return "PM" if minutes >= 720 else "AM"


def safe_str(value):
    return str(value) if value else "null"


def nested_set(d, keys, value):
    """Insert value into nested dict path (list at end)."""
    for k in keys[:-1]:
        d = d.setdefault(k, {})
    d.setdefault(keys[-1], []).append(value)


def sort_nested_dict(d):
    if not isinstance(d, dict):
        return d
    return {k: sort_nested_dict(v) for k, v in sorted(d.items())}


# === Section grouping ===

def restructure_sections_with_subsections(d, _path=None):
    """Group A1, A2, etc. under A → 'Subsections', safely (no self-nesting)."""
    if not isinstance(d, dict):
        return d

    if _path is None:
        _path = []

    new_d = {}
    subsections_map = {}

    for key, val in d.items():
        # Skip irrelevant keys
        if not isinstance(key, str) or key in ["time", "classes", "Subsections"]:
            new_d[key] = val
            continue

        match = re.match(r"^([A-Z]+)(\d+)$", key)
        if match:
            parent = match.group(1)
            if parent in _path:  # avoid recursive self-nesting
                new_d[key] = val
            else:
                subsections_map.setdefault(parent, {})[key] = val
        else:
            new_d[key] = val

    # Attach subsections safely
    for parent, subs in subsections_map.items():
        if parent in new_d:
            existing_subs = new_d[parent].get("Subsections", {})
            existing_subs.update(subs)
            new_d[parent]["Subsections"] = existing_subs
        else:
            new_d[parent] = {"Subsections": subs}

    # Recurse deeper
    for key, val in list(new_d.items()):
        if isinstance(val, dict):
            new_d[key] = restructure_sections_with_subsections(val, _path + [key])

    return new_d


# === Day ordering ===

WEEKDAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def order_days(d):
    if not isinstance(d, dict):
        return d

    new_d = {}
    subsections = d.get("Subsections", {})

    # Add days in correct order
    for day in WEEKDAY_ORDER:
        if day in d:
            new_d[day] = order_days(d[day])

    # Add remaining keys
    for k, v in d.items():
        if k not in WEEKDAY_ORDER and k != "Subsections":
            new_d[k] = order_days(v)

    # Add subsections
    if subsections:
        new_d["Subsections"] = {s: order_days(v) for s, v in subsections.items()}

    return new_d


# === Main Processing ===

input_path = Path("5)_Timetable_Class_Detailed.json")
output_path = Path("6)_TimeTable_Structured.json")

with open(input_path, "r", encoding="utf-8") as f:
    timetable = json.load(f)

structured = {
    "BS": {}, "MS": {}, "PHD": {},
    "Other": {"Repeat": {}, "Elective": {}, "Tutorial": {}, "OtherClasses": {}}
}

for day, data in timetable.items():
    if "Classes" not in data:
        continue

    for cls in data["Classes"]:
        subj = cls.get("ParsedSubject", {})
        batch_info = cls.get("ParsedCourseBatch", {})

        degree = (batch_info.get("degree") or "Other").upper()
        course_list = subj.get("course")
        course = course_list[0] if course_list else subj.get("subject") or "null"
        batch = batch_info.get("batch") or subj.get("batch") or "null"
        section = (subj.get("section") or ["null"])[0]

        is_elective = batch_info.get("is_elective") or subj.get("is_elective")
        is_repeat = batch_info.get("is_repeat") or subj.get("is_repeat")
        is_tutorial = subj.get("isTutorial")
        is_phd = subj.get("is_PHD", False)

        name = subj.get("subject") or cls.get("text") or "Unknown"
        cls_type = "Lab" if subj.get("isLab") else "Class"
        room = cls.get("RoomName")
        lab = cls.get("LabName")
        location = room or lab or "null"
        subsection = subj.get("subsection")
        text_full = cls.get("text") or ""
        course_batch_text = cls.get("CourseBatch") or ""

        # --- Info tags ---
        info_tags = []

        if cls.get("is_reSchedule") or subj.get("is_reSchedule"):
            info_tags.append("ReSchedule")

        if subj.get("is_cancelled", False):
            info_tags.append("Cancelled")


        # --- Root dict ---
        if is_phd:
            root = structured["PHD"]
        elif is_repeat:
            root = structured["Other"]["Repeat"]
        elif is_elective:
            root = structured["Other"]["Elective"]
        elif is_tutorial:
            root = structured["Other"]["Tutorial"]
        elif "MS" in degree:
            root = structured["MS"]
        elif "BS" in degree:
            root = structured["BS"]
        else:
            root = structured["Other"]["OtherClasses"]

        # === Time parsing ===
        time_data = []

        # Prefer ParsedSubject["time_slot"] if valid
        time_slot = subj.get("time_slot")
        if time_slot and "-" in time_slot:
            try:
                start_text, end_text = [x.strip() for x in time_slot.split("-")]
                am_pm = subj.get("AM_PM", "AM")

                start_val = parse_time_to_minutes(start_text, am_pm)
                end_val = parse_time_to_minutes(end_text, am_pm)
                if start_val is not None and end_val is not None:
                    if end_val < start_val:
                        end_val += 12 * 60
                    time_data.append({
                        "start_text": start_text,
                        "end_text": end_text,
                        "start_val": start_val,
                        "end_val": end_val
                    })
            except Exception:
                pass

        # Fallback: TimeIntervals if time_slot missing
        if not time_data:
            for t in cls.get("TimeIntervals", []):
                if "text" not in t or "-" not in t["text"]:
                    continue
                start_text, end_text = [x.strip() for x in t["text"].split("-")]
                am_pm = t.get("AM_PM", "AM")

                start_val = parse_time_to_minutes(start_text, am_pm)
                end_val = parse_time_to_minutes(end_text, am_pm)
                if start_val is None or end_val is None:
                    continue
                if end_val < start_val:
                    end_val += 12 * 60
                time_data.append({
                    "start_text": start_text,
                    "end_text": end_text,
                    "start_val": start_val,
                    "end_val": end_val
                })

        for t in time_data:
            start_am_pm = minutes_to_am_pm(t["start_val"])
            end_am_pm = minutes_to_am_pm(t["end_val"])

            time_entry = {
                "start": {"text": t["start_text"], "AM_PM": start_am_pm, "value": t["start_val"]},
                "end": {"text": t["end_text"], "AM_PM": end_am_pm, "value": t["end_val"]}
            }

            detailed = {
                "Text": text_full,
                "CourseBatch": course_batch_text,
                "RoomName": cls.get("RoomName") or cls.get("LabName"),
                "TimeIntervals": [{"text": f"{t['start_text']}-{t['end_text']}", "AM_PM": start_am_pm}]
            }

            class_entry = {
                "name": name,
                "type": cls_type,
                "location": location,
                "sub_Section": subsection,
                "info": info_tags,
                "detailed": detailed
            }

            nested_set(
                root,
                [safe_str(course), safe_str(batch), safe_str(section), day],
                {"time": time_entry, "classes": [class_entry]}
            )


# === Sort, restructure, order ===
for key in ["BS", "MS", "PHD"]:
    if isinstance(structured[key], dict):
        structured[key] = sort_nested_dict(structured[key])
        for course_key in structured[key]:
            for batch_key in structured[key][course_key]:
                structured[key][course_key][batch_key] = restructure_sections_with_subsections(
                    structured[key][course_key][batch_key]
                )
                structured[key][course_key][batch_key] = order_days(
                    structured[key][course_key][batch_key]
                )

for sub_key in structured["Other"]:
    if isinstance(structured["Other"][sub_key], dict):
        structured["Other"][sub_key] = sort_nested_dict(structured["Other"][sub_key])
        for course_key in structured["Other"][sub_key]:
            for batch_key in structured["Other"][sub_key][course_key]:
                structured["Other"][sub_key][course_key][batch_key] = restructure_sections_with_subsections(
                    structured["Other"][sub_key][course_key][batch_key]
                )
                structured["Other"][sub_key][course_key][batch_key] = order_days(
                    structured["Other"][sub_key][course_key][batch_key]
                )

# === Add "Update" header ===
utc_now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
pkt_tz = pytz.timezone("Asia/Karachi")
pkt_now = datetime.now(pkt_tz).strftime("%Y-%m-%d %I:%M:%S %p PKT")

update_block = {
    "Update": {
        "status": "success",
        "message": "Timetable extraction completed successfully.",
        "last_updated_utc": utc_now,
        "local_time_pkt": pkt_now
    }
}

# Merge so "Update" appears first
final_output = {**update_block, **structured}

# === Save JSON ===
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(final_output, f, indent=2, ensure_ascii=False)

print(f"✅ Structured timetable saved to {output_path}")

