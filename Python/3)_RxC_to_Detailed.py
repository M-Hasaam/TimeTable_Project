import json
import re

def detect_types_by_position(sheet_data):
    """
    Assigns 'type' to each cell using positional logic:
      - Detects Room/Lab sections, CourseBatch zones, headers, and breaks
      - Stops CourseBatch/HeaderText tagging once a SectionHeader appears
      - Adds 'AM_PM' field to TimeInterval cells (based on order and hour rollover)
    """
    # === Step 1: Collect all "Room" / "Lab" separators ===
    separators = []
    section_rows = set()
    for row in sheet_data:
        for cell in row["data"]:
            text = (cell.get("text") or "").strip().lower()
            if text in ("room", "lab"):
                separators.append({
                    "row": row["row"],
                    "col": cell["col"],
                    "kind": "Room" if text == "room" else "Lab"
                })
                section_rows.add(row["row"])  # mark section header rows

    # === Step 2: Classify all cells ===
    for row in sheet_data:
        r = row["row"]

        # --- Skip CourseBatch/HeaderText detection if a SectionHeader is in or above this row ---
        if any(sr <= r for sr in section_rows):
            section_started = True
        else:
            section_started = False

        course_batch_zone = False
        cells_sorted = sorted(row["data"], key=lambda x: x["col"])

        for cell in cells_sorted:
            c = cell["col"]
            text = (cell.get("text") or "").strip()

            # --- Empty ---
            if not text:
                cell["type"] = "Empty"
                continue

            # --- Detect if this cell itself is a SectionHeader ---
            if text.lower() in ("room", "lab"):
                cell["type"] = "SectionHeader"
                continue

            # --- Stop header/batch logic once SectionHeader started ---
            if section_started:
                pass
            else:
                # --- Detect Course Batch early (before header) ---
                if not course_batch_zone and re.search(r'\b(BS|CS|DS|MS)\b', text, re.IGNORECASE):
                    course_batch_zone = True
                    cell["type"] = "CourseBatch"
                    continue
                elif course_batch_zone:
                    cell["type"] = "CourseBatch"
                    continue

                # --- Header text ---
                if r <= 2 and c in (2, 4):
                    cell["type"] = "HeaderText"
                    continue

            # --- Section detection using separators ---
            candidates = [s for s in separators if s["col"] <= c and s["row"] <= r]
            if candidates:
                best = max(candidates, key=lambda s: (s["row"], s["col"]))
                if r == best["row"]:
                    if c == best["col"]:
                        cell["type"] = "SectionHeader"
                    elif c > best["col"]:
                        cell["type"] = "TimeInterval"
                    else:
                        cell["type"] = "Text"
                    continue
                elif r > best["row"]:
                    if c == best["col"]:
                        cell["type"] = "RoomName" if best["kind"] == "Room" else "LabName"
                    elif c > best["col"]:
                        cell["type"] = "ClassRoom" if best["kind"] == "Room" else "ClassLab"
                    else:
                        cell["type"] = "Text"
                    continue

            # --- Number column ---
            if c == 1 and text.isdigit():
                cell["type"] = "Number"
                continue

            # --- Break ---
            if "break" in text.lower():
                cell["type"] = "Break"
                continue

            # --- Default ---
            cell["type"] = "Text"

    # === Step 3: Add AM/PM info for all TimeInterval rows ===
    for row in sheet_data:
        time_cells = [c for c in row["data"] if c.get("type") == "TimeInterval"]
        if not time_cells:
            continue

        time_cells_sorted = sorted(time_cells, key=lambda x: x["col"])
        am_pm_flag = "AM"

        for cell in time_cells_sorted:
            text = cell.get("text", "")
            # Extract first hour number
            match = re.match(r"(\d{1,2}):", text)
            if match:
                hour = int(match.group(1))
                # If we cross from 12 or less -> next cycle is PM
                if hour == 12:
                    am_pm_flag = "PM"
                elif am_pm_flag == "AM" and hour < 8:  # assume morning times start ~8:00
                    am_pm_flag = "PM"

            cell["AM_PM"] = am_pm_flag

    return sheet_data


# === MAIN EXECUTION ===
with open("2)_Timetable_RxC.json", "r", encoding="utf-8") as f:
    timetable = json.load(f)

for sheet_name, sheet_data in timetable.items():
    print(f"🧩 Processing {sheet_name}...")
    timetable[sheet_name] = detect_types_by_position(sheet_data)

# Save output
output_file = "3)_Timetable_Detailed_RxC.json"
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(timetable, f, indent=2, ensure_ascii=False)

print(f"\n✅ Done! Saved detailed position-based file as {output_file}")


# === CLEAN AND SAVE CLEANED JSON ===
def clean_empty_cells(timetable):
    """Remove empty cells (type='Empty' or empty text) from all sheets."""
    cleaned = {}
    for sheet_name, rows in timetable.items():
        new_rows = []
        for row in rows:
            filtered_cells = [
                cell for cell in row["data"]
                if cell.get("type") != "Empty" and (cell.get("text") or "").strip()
            ]
            if filtered_cells:
                new_rows.append({
                    "row": row["row"],
                    "data": filtered_cells
                })
        cleaned[sheet_name] = new_rows
    return cleaned


with open("3)_Timetable_Detailed_RxC.json", "r", encoding="utf-8") as f:
    detailed_data = json.load(f)

cleaned_data = clean_empty_cells(detailed_data)

cleaned_output_file = "3)_Timetable_Detailed_Cleaned_RxC.json"
with open(cleaned_output_file, "w", encoding="utf-8") as f:
    json.dump(cleaned_data, f, indent=2, ensure_ascii=False)

print(f"🧹 Cleaned version saved as {cleaned_output_file}")
