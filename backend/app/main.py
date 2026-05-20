import csv
import uuid
from dataclasses import dataclass
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.config import settings
from app.services.openai_mvp import analyze_screenshot

ALLOWED_EXT = {".png", ".jpg", ".jpeg", ".webp"}

app = FastAPI(title="AI QA Agent MVP")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.allowed_origins.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@dataclass
class StoredUpload:
    path: Path
    original_filename: str


uploads_registry: dict[str, StoredUpload] = {}
analysis_registry: dict[str, dict] = {}

settings.upload_path.mkdir(parents=True, exist_ok=True)
settings.export_path.mkdir(parents=True, exist_ok=True)

app.mount("/uploads", StaticFiles(directory=str(settings.upload_path)), name="uploads")


class AnalyzeRequest(BaseModel):
    upload_id: str


@app.get("/health")
def health() -> dict:
    return {"ok": True}


@app.post("/upload")
async def upload(image: UploadFile = File(...)) -> dict:
    if not image.filename:
        raise HTTPException(status_code=400, detail="Missing filename")

    suffix = Path(image.filename).suffix.lower()
    if suffix not in ALLOWED_EXT:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type {suffix!r}. Allowed: {sorted(ALLOWED_EXT)}",
        )

    upload_id = str(uuid.uuid4())
    dest_name = f"{upload_id}{suffix}"
    dest_path = settings.upload_path / dest_name

    data = await image.read()
    if len(data) > 15 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 15MB)")

    dest_path.write_bytes(data)
    uploads_registry[upload_id] = StoredUpload(path=dest_path, original_filename=image.filename)

    return {
        "upload_id": upload_id,
        "image_url": f"/uploads/{dest_name}",
        "original_filename": image.filename,
    }


@app.post("/analyze")
def analyze(body: AnalyzeRequest) -> dict:
    rec = uploads_registry.get(body.upload_id)
    if not rec or not rec.path.is_file():
        raise HTTPException(status_code=404, detail="upload_id not found")

    try:
        result = analyze_screenshot(rec.path)
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"OpenAI error: {e}") from e

    payload = {
        "upload_id": body.upload_id,
        "image_url": f"/uploads/{rec.path.name}",
        "original_filename": rec.original_filename,
        **result,
    }
    analysis_registry[body.upload_id] = payload
    return payload


@app.get("/export/csv/{upload_id}")
def export_csv(upload_id: str) -> FileResponse:
    result = analysis_registry.get(upload_id)
    if not result:
        raise HTTPException(status_code=404, detail="No analyzed report found for this upload_id")

    rows = result.get("tests", {}).get("test_cases", [])
    csv_path = settings.export_path / f"{upload_id}.csv"
    workflow_names = ", ".join(
        str(w.get("name", "")).strip() for w in result.get("ui", {}).get("workflows", []) if w.get("name")
    )
    page_name = result.get("ui", {}).get("page_name", "")

    with csv_path.open("w", encoding="utf-8", newline="") as fp:
        writer = csv.DictWriter(
            fp,
            fieldnames=[
                "title",
                "priority",
                "category",
                "steps",
                "expected_result",
                "page_name",
                "workflows",
            ],
        )
        writer.writeheader()
        for tc in rows:
            steps = tc.get("steps", [])
            if not isinstance(steps, list):
                steps = [str(steps)]
            writer.writerow(
                {
                    "title": tc.get("title", ""),
                    "priority": tc.get("priority", ""),
                    "category": tc.get("category", ""),
                    "steps": " | ".join(str(s) for s in steps),
                    "expected_result": tc.get("expected_result", ""),
                    "page_name": page_name,
                    "workflows": workflow_names,
                }
            )

    return FileResponse(path=csv_path, filename=f"qa_report_{upload_id}.csv", media_type="text/csv")
