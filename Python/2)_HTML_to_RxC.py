from bs4 import BeautifulSoup
import re, json, os
from collections import defaultdict

# ======= FUNCTIONS =======

def extract_colors_from_css(soup):
    """Extract background and text colors from embedded CSS."""
    style_map = {}
    for style_tag in soup.find_all("style"):
        css = style_tag.string or ""
        for match in re.finditer(r'\.ritz\s+\.waffle\s+\.([a-zA-Z0-9_-]+)\s*\{([^}]+)\}', css):
            cls = match.group(1)
            rules = match.group(2)
            bg = fg = None
            if "background-color" in rules:
                bg_match = re.search(r'background-color:\s*([^;]+)', rules)
                if bg_match:
                    bg = bg_match.group(1).strip()
            if "color" in rules:
                fg_match = re.search(r'color:\s*([^;]+)', rules)
                if fg_match:
                    fg = fg_match.group(1).strip()
            if bg or fg:
                style_map[cls] = {"bg": bg, "fg": fg}
    return style_map


def extract_table_with_colors(html):
    """Extract cell text, colors, and positions from the first <table>."""
    soup = BeautifulSoup(html, "html.parser")
    style_map = extract_colors_from_css(soup)
    table = soup.find("table")

    if not table:
        print("⚠️ No <table> found in HTML.")
        return []

    data = []
    # tracks column occupancy for each row due to rowspan
    span_map = defaultdict(dict)

    for r_idx, row in enumerate(table.find_all("tr"), start=1):
        col_pos = 1  # real column position in grid
        while col_pos in span_map[r_idx]:  # skip cells extended downwards
            col_pos += 1

        for cell in row.find_all(["td", "th"]):
            classes = cell.get("class", [])
            bgColor = fgColor = None
            for cls in classes:
                if cls in style_map:
                    if style_map[cls].get("bg"):
                        bgColor = style_map[cls]["bg"]
                    if style_map[cls].get("fg"):
                        fgColor = style_map[cls]["fg"]

            rowspan = int(cell.get("rowspan", "1"))
            colspan = int(cell.get("colspan", "1"))

            left = col_pos
            right = col_pos + colspan - 1
            top = r_idx
            bottom = r_idx + rowspan - 1

            # Mark columns below as occupied (for rowspan)
            if rowspan > 1:
                for rr in range(r_idx + 1, r_idx + rowspan):
                    for cc in range(left, right + 1):
                        span_map[rr][cc] = True

            text = cell.get_text(strip=True)
            data.append({
                "row": r_idx,
                "col": left,
                "text": text,
                "bgColor": bgColor,
                "fgColor": fgColor,
                "position": {
                    "top": top,
                    "left": left,
                    "bottom": bottom,
                    "right": right
                }
            })

            # move to next available column after this cell
            col_pos = right + 1
            while col_pos in span_map[r_idx]:  # skip cells under rowspan
                col_pos += 1

    return data


def process_html_to_json(html_path, output_path):
    """Parse an HTML file and save extracted table data as JSON."""
    with open(html_path, encoding="utf-8") as f:
        html = f.read()

    data = extract_table_with_colors(html)
    print(f"✅ Extracted {len(data)} cells from {os.path.basename(html_path)}")

    grouped = defaultdict(list)
    for cell in data:
        row = cell["row"]
        grouped[row].append({
            "col": cell["col"],
            "text": cell["text"],
            "bgColor": cell["bgColor"],
            "fgColor": cell["fgColor"],
            "position": cell["position"]
        })

    structured = []
    for new_row, row in enumerate(sorted(grouped.keys())[1:], start=1):  # 👈 skip row 1, reindex from 1
        structured.append({
            "row": new_row,
            "data": grouped[row]
        })

    print(f"💾 Saved: {output_path}")
    return structured


# ======= MAIN EXECUTION =======

html_files = [
    "WELCOME.html",
    "MONDAY.html",
    "TUESDAY.html",
    "WEDNESDAY.html",
    "THURSDAY.html",
    "FRIDAY.html"
]

combined_data = {}

for html_file in html_files:
    if not os.path.exists(html_file):
        print(f"⚠️ Missing file: {html_file}, skipping...")
        continue

    base_name = os.path.splitext(os.path.basename(html_file))[0]
    pretty_name = base_name.capitalize()
    output_file = f"{base_name}_RxC.json"

    structured = process_html_to_json(html_file, output_file)
    combined_data[pretty_name] = structured

# --- Save combined JSON ---
combined_output = "2)_Timetable_RxC.json"
with open(combined_output, "w", encoding="utf-8") as f:
    json.dump(combined_data, f, indent=2, ensure_ascii=False)

print(f"\n🗂 Combined all into: {combined_output}")
print("🎉 All sheets processed successfully!")
