import json
import re

INPUT_FILE = "4)_Timetable_Class.json"
OUTPUT_FILE = "5)_Timetable_Class_Detailed.json"

# -----------------------------
#  Subject parser (improved)
# -----------------------------

def parse_subject(subject_str):
    """
    Enhanced parser to handle:
    - Multiple parentheses like "(CS-Z)" and "(B-232)"
    - 'International Students' flag
    - Room number detection both inside and outside parentheses
    - PhD class detection
    - Cancelled class detection
    """

    if not subject_str:
        return {
            "subject": None,
            "course": [],
            "section": [],
            "batch": None,
            "subsection": None,
            "time_slot": None,
            "is_reSchedule": False,
            "isLab": False,
            "isTutorial": False,
            "is_international": False,
            "is_PHD": False,
            "is_cancelled": False,
            "RoomNo": None,
            "AM_PM": None
        }

    text = subject_str.strip()

    # --- Detect flags
    is_reSchedule = bool(re.search(r'\b(ReSch|Resch|Reschedule)\b', text, re.IGNORECASE))
    isLab = bool(re.search(r'\bLab\b', text, re.IGNORECASE))
    isTutorial = bool(re.search(r'\bTutorial\b', text, re.IGNORECASE))
    is_international = "international students" in text.lower()
    is_PHD = "phd" in text.lower()
    is_cancelled = bool(re.search(r'\b(cancel|cancelled|canceled)\b', text, re.IGNORECASE))

    # --- Extract all parenthesis groups
    all_parenthesis = re.findall(r'\(([^)]+)\)', text)

    subject = text.split("(")[0].strip()  # before first parentheses
    course = []
    section = []
    batch = None
    subsection = None
    room_no = None
    extra_time = None

    # Handle "(CS-Z)" and "(PhD)" etc.
    if all_parenthesis:
        first = all_parenthesis[0]

        # Handle "PhD (Reserved)" specially
        if subject.lower() == "phd" and first.lower() == "reserved":
            return {
                "subject": "PhD",
                "course": [],
                "section": [],
                "batch": None,
                "subsection": None,
                "time_slot": None,
                "is_reSchedule": is_reSchedule,
                "isLab": isLab,
                "isTutorial": isTutorial,
                "is_international": is_international,
                "is_PHD": True,
                "is_cancelled": is_cancelled,
                "RoomNo": None,
                "AM_PM": None
            }

        # Handle normal (CS-Z) style
        if "-" in first:
            main, sec = first.split("-", 1)
            course = [c.strip() for c in main.split("/")]
            section = [s.strip() for s in re.split(r'[/]', sec)]
        else:
            course = [first.strip()]

        # Check for room no or batch in later parentheses
        for group in all_parenthesis[1:]:
            if re.match(r"^[A-Z]-\d+$", group.strip()):
                room_no = group.strip()
            elif re.match(r"^\d{2,4}$", group.strip()):
                batch = group.strip()

    # --- Detect trailing room number like "D-301" outside parentheses
    outside_room_match = re.search(r"\b([A-Z]-\d+)\b$", text)
    if outside_room_match:
        room_no = outside_room_match.group(1)

    # --- Time slot detection (if present)
    time_match = re.search(r"(\d{2}:\d{2}-\d{2}:\d{2})", text)
    if time_match:
        extra_time = time_match.group(1)

    return {
        "subject": subject,
        "course": course if course else [],
        "section": section if section else [],
        "batch": batch,
        "subsection": subsection,
        "time_slot": extra_time,
        "is_reSchedule": is_reSchedule,
        "isLab": isLab,
        "isTutorial": isTutorial,
        "is_international": is_international,
        "is_PHD": is_PHD,
        "is_cancelled": is_cancelled,
        "RoomNo": room_no,
        "AM_PM": None
    }

# -----------------------------
#  CourseBatch parser
# -----------------------------
def parse_program_info(color_linked_str):
    result = {
        "degree": None,
        "course": None,
        "batch": None,
        "is_elective": False,
        "is_repeat": False
    }

    if not color_linked_str:
        return result

    text = str(color_linked_str).strip()

    if "Elective" in text:
        result["is_elective"] = True
    if "Repeat" in text:
        result["is_repeat"] = True

    match = re.match(r'^([A-Z]+)\s+([A-Z]+)?\s*\(([^)]+)\)?$', text)
    if match:
        result["degree"] = match.group(1)
        if match.group(2):
            result["course"] = match.group(2)
            result["batch"] = match.group(3)
        else:
            result["course"] = match.group(3)
        return result

    match_alt = re.match(r'^([A-Z]+)\s*\(([^)]+)\)$', text)
    if match_alt:
        result["degree"] = match_alt.group(1)
        result["course"] = match_alt.group(2)
        return result

    result["degree"] = text
    return result

# -----------------------------
#  AM/PM determination helpers
# -----------------------------
def get_am_pm_from_time(time_str):
    match = re.match(r"(\d{1,2}):(\d{2})", time_str)
    if not match:
        return None
    hour = int(match.group(1))
    return "PM" if hour >= 12 else "AM"

def determine_am_pm_for_subject(class_cell, time_interval_rows):
    parsed_subject = class_cell.get("ParsedSubject", {})
    time_slot = parsed_subject.get("time_slot")
    if not time_slot:
        return None

    start_time = time_slot.split("-")[0].strip()

    time_intervals = class_cell.get("TimeIntervals", [])
    if time_intervals:
        for interval in time_intervals:
            interval_text = interval["text"]
            if interval_text.startswith(start_time[:5]):
                return interval["AM_PM"]
        return time_intervals[-1]["AM_PM"]

    row_idx = class_cell.get("row_idx")
    if row_idx is not None and time_interval_rows:
        for row_info in time_interval_rows:
            if row_info.get("row") == row_idx:
                for interval in row_info.get("TimeIntervals", []):
                    if interval["text"].startswith(start_time[:5]):
                        return interval["AM_PM"]

    return get_am_pm_from_time(start_time)

# -----------------------------
#  Main processing
# -----------------------------
def enrich_timetable(input_path, output_path):
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    for sheet_name, content in data.items():
        time_interval_rows = content.get("TimeIntervalRows", [])
        classes = content.get("Classes", [])

        for cls in classes:
            cls["ParsedSubject"] = parse_subject(cls.get("text"))
            cls["ParsedCourseBatch"] = parse_program_info(cls.get("CourseBatch"))

            am_pm = determine_am_pm_for_subject(cls, time_interval_rows)
            cls["ParsedSubject"]["AM_PM"] = am_pm

        content["Classes"] = classes
        data[sheet_name] = content

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"✅ Saved enriched timetable → {output_path}")

# -----------------------------
#  Runner
# -----------------------------
if __name__ == "__main__":
    enrich_timetable(INPUT_FILE, OUTPUT_FILE)
