import json
import requests
from pathlib import Path

INPUT = Path("7)_Structured_Simple.json")
OUTPUT = Path("8)_Cleaned.json")

URL_HIDE = "https://timetable-server-gxld.onrender.com/api/tohide"
URL_EDIT = "https://timetable-server-gxld.onrender.com/api/toedit"

ACTIVE = False  # ❗ change to False to disable all modifications

def match_hide(entry, rule):
    for k, v in rule.items():
        if k.startswith("_"):
            continue
        if entry.get(k) == v:
            return True
    return False

def match_edit(entry, rule):
    edit_block = rule["edit"]
    for k, v in edit_block.items():
        if entry.get(k) != v:
            return False
    return True

def apply_edits(entry, TO_EDIT):
    for rule in TO_EDIT:
        if match_edit(entry, rule):
            for k, v in rule["to"].items():
                entry[k] = v
    return entry

def deep_process(node, TO_HIDE, TO_EDIT):
    if isinstance(node, list):
        out = []
        for item in node:
            if isinstance(item, dict):
                if ACTIVE:
                    hidden = False
                    for rule in TO_HIDE:
                        if match_hide(item, rule):
                            hidden = True
                            break
                    if hidden:
                        continue
                    item = apply_edits(item, TO_EDIT)
            processed = deep_process(item, TO_HIDE, TO_EDIT)
            out.append(processed)
        return out

    if isinstance(node, dict):
        new_obj = {}
        for k, v in node.items():
            new_obj[k] = deep_process(v, TO_HIDE, TO_EDIT)
        return new_obj

    return node

with open(INPUT, "r", encoding="utf-8") as f:
    data = json.load(f)

if ACTIVE:
    TO_HIDE = requests.get(URL_HIDE).json()
    TO_EDIT = requests.get(URL_EDIT).json()
    cleaned = deep_process(data, TO_HIDE, TO_EDIT)
else:
    cleaned = data  # return input as-is

with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(cleaned, f, indent=2, ensure_ascii=False)

print("✅ Saved output to", OUTPUT)
