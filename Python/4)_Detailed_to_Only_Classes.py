import json

INFILE = "3)_Timetable_Detailed_Cleaned_RxC.json"
OUTFILE = "4)_Timetable_Class.json"

def pos(cell):
    p = cell.get("position", {})
    return int(p.get("top", 0)), int(p.get("left", 0)), int(p.get("bottom", 0)), int(p.get("right", 0))

def choose_room_lab_by_row(room_cells, class_left, class_top):
    """Find the nearest room/lab cell to the left on the same row."""
    cands = [c for c in room_cells if int(c["position"]["top"]) == class_top and int(c["position"]["left"]) <= class_left]
    if not cands:
        return None
    return max(cands, key=lambda x: int(x["position"]["left"]))

def find_section_header_above(section_headers, class_top):
    """
    Find the nearest SectionHeader cell ABOVE the given class row.
    Returns its text ('Room', 'Lab', etc.) and top position.
    """
    above = [(int(s["position"]["top"]), s) for s in section_headers if int(s["position"]["top"]) <= class_top]
    if not above:
        return None, None
    top, cell = max(above, key=lambda x: x[0])
    return cell.get("text"), top

def choose_time_interval_for_section(time_cells, section_top, class_left, class_right):
    """
    Return all time intervals that belong to the same section header row (by top position).
    """
    overlapping = []
    for t in time_cells:
        t_top, t_left, t_bottom, t_right = pos(t)
        # Only include time intervals from this section header row
        if t_top == section_top and not (t_right < class_left or t_left > class_right):
            overlapping.append((t_left, t))
    overlapping.sort(key=lambda x: x[0])
    return [{"text": t.get("text"), "AM_PM": t.get("AM_PM")} for _, t in overlapping]

def choose_course_batch(course_cells, class_bg, class_fg, class_top):
    candidates = []
    for c in course_cells:
        cbg = (c.get("bgColor") or "").lower()
        cfg = (c.get("fgColor") or "").lower()
        if (class_bg and cbg == class_bg.lower()) or (class_fg and cfg == class_fg.lower()):
            t_top = int(c["position"].get("top", 0))
            if t_top <= class_top:
                candidates.append((c, t_top))
    if not candidates:
        return None
    candidates.sort(key=lambda x: -x[1])
    return candidates[0][0]

# === MAIN ===
with open(INFILE, "r", encoding="utf-8") as fh:
    timetable = json.load(fh)

output = {}
TIME_ROWS_AT_END = True  # change to False if you want them at the start

for sheet_name, rows in timetable.items():
    time_cells = []
    course_cells = []
    room_cells = []
    lab_cells = []
    section_headers = []
    time_rows = []

    # Collect all relevant cells
    for row in rows:
        time_in_row = [c for c in row["data"] if c.get("type") == "TimeInterval"]
        if time_in_row:
            time_rows.append({
                "row": row["row"],
                "TimeIntervals": [
                    {
                        "text": c.get("text"),
                        "AM_PM": c.get("AM_PM"),
                        "position": c.get("position"),
                        "col": c.get("col")
                    }
                    for c in time_in_row
                ]
            })

        for c in row["data"]:
            t = c.get("type")
            if t == "TimeInterval":
                time_cells.append(c)
            elif t == "CourseBatch":
                course_cells.append(c)
            elif t == "RoomName":
                room_cells.append(c)
            elif t == "LabName":
                lab_cells.append(c)
            elif t == "SectionHeader":
                section_headers.append(c)

    # Build class entries
    classes = []
    for row in rows:
        for cell in row["data"]:
            if cell.get("type") not in ("ClassRoom", "ClassLab"):
                continue

            class_top = int(cell["position"].get("top", 0))
            class_left = int(cell["position"].get("left", 0))
            class_right = int(cell["position"].get("right", 0))

            # Identify which SectionHeader this class belongs to
            section_name, section_top = find_section_header_above(section_headers, class_top)

            # Get intervals only from that section’s header row
            time_matches = []
            if section_top is not None:
                time_matches = choose_time_interval_for_section(time_cells, section_top, class_left, class_right)

            room = choose_room_lab_by_row(room_cells, class_left, class_top)
            lab = choose_room_lab_by_row(lab_cells, class_left, class_top)
            cb = choose_course_batch(course_cells, cell.get("bgColor"), cell.get("fgColor"), class_top)

            entry = {
                "sheet": sheet_name,
                "type": cell.get("type"),
                "text": cell.get("text"),
                "bgColor": cell.get("bgColor"),
                "fgColor": cell.get("fgColor"),
                "position": cell.get("position"),
                "row_idx": row.get("row"),
                "col": cell.get("col"),
                "RoomName": room.get("text") if room else None,
                "LabName": lab.get("text") if lab else None,
                "SectionHeader": section_name,  # helpful for debugging
                "TimeIntervals": time_matches if time_matches else [],
                "CourseBatch": cb.get("text") if cb else None
            }

            classes.append(entry)

    # Combine
    output[sheet_name] = (
        {"Classes": classes, "TimeIntervalRows": time_rows}
        if TIME_ROWS_AT_END
        else {"TimeIntervalRows": time_rows, "Classes": classes}
    )

# Save
with open(OUTFILE, "w", encoding="utf-8") as fh:
    json.dump(output, fh, indent=2, ensure_ascii=False)

print(f"✅ Saved {OUTFILE} with {sum(len(v['Classes']) for v in output.values())} classes and {sum(len(v['TimeIntervalRows']) for v in output.values())} time rows.")
