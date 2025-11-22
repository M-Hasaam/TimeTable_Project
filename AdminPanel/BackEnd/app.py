from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
import os
from typing import Any, Dict

os.makedirs("uploads", exist_ok=True)
os.makedirs("data", exist_ok=True)

MANUAL_PATH = os.path.join("data", "manual_overrides.json")

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def load_manual() -> Dict[str, Any]:
    if not os.path.exists(MANUAL_PATH):
        with open(MANUAL_PATH, "w") as f:
            json.dump({}, f)
    with open(MANUAL_PATH, "r") as f:
        try:
            return json.load(f)
        except Exception:
            return {}

def write_manual(data: Dict[str, Any]) -> None:
    tmp = MANUAL_PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, MANUAL_PATH)

class ManualPayload(BaseModel):
    data: Dict[str, Any]

@app.get("/overrides")
def get_overrides():
    return load_manual()

@app.post("/overrides")
def replace_overrides(payload: ManualPayload):
    write_manual(payload.data)
    return {"status": "ok"}

@app.post("/override/slot")
def patch_slot(payload: ManualPayload):
    manual = load_manual()
    incoming = payload.data
    for class_key, slots in incoming.items():
        if class_key not in manual:
            manual[class_key] = {}
        for slot_key, changes in slots.items():
            if slot_key not in manual[class_key]:
                manual[class_key][slot_key] = {}
            for k, v in changes.items():
                manual[class_key][slot_key][k] = v
    write_manual(manual)
    return {"status": "ok"}

@app.post("/upload_excel")
async def upload_excel(file: UploadFile = File(...)):
    filename = os.path.basename(file.filename)
    if not filename.lower().endswith((".xlsx", ".xls")):
        raise HTTPException(status_code=400, detail="not an excel file")
    dest = os.path.join("uploads", filename)
    content = await file.read()
    with open(dest, "wb") as f:
        f.write(content)
    return {"status": "uploaded", "filename": filename}

@app.get("/download_manual")
def download_manual():
    if not os.path.exists(MANUAL_PATH):
        raise HTTPException(status_code=404)
    return FileResponse(MANUAL_PATH, media_type="application/json", filename="manual_overrides.json")
