"""FastAPI local web server for the 100% offline F-1 Visa Extractor & Auditor."""

import asyncio
from datetime import date
from pathlib import Path
import tempfile

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse

from app.graph import graph

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
INDEX_HTML = STATIC_DIR / "index.html"

app = FastAPI(
    title="F-1 Visa Local AI Copilot",
    description="100% offline F-1 Visa document extractor and compliance auditor.",
    version="1.0.0",
)


@app.get("/", include_in_schema=False)
async def serve_index() -> FileResponse:
    """Serve the offline single-page web UI."""
    if not INDEX_HTML.is_file():
        raise HTTPException(status_code=404, detail="static/index.html not found")
    return FileResponse(INDEX_HTML, media_type="text/html")


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Lightweight health check endpoint."""
    return {"status": "ok"}


async def _save_validated_pdf(upload: UploadFile, dest_path: Path, label: str) -> None:
    """Validate an uploaded PDF and save it to disk."""
    content = await upload.read()
    if not content:
        raise HTTPException(status_code=400, detail=f"{label} file is empty.")

    filename = (upload.filename or "").lower()
    if not filename.endswith(".pdf") and not content.startswith(b"%PDF"):
        raise HTTPException(
            status_code=400,
            detail=f"{label} must be a valid PDF file (got '{upload.filename}').",
        )

    dest_path.write_bytes(content)


@app.post("/audit-packet")
async def audit_packet(
    passport: UploadFile = File(...),
    admit_letter: UploadFile = File(...),
    bank_statement: UploadFile = File(...),
) -> JSONResponse:
    """Accept 3 uploaded PDFs, run the LangGraph F-1 audit pipeline, and return JSON."""
    with tempfile.TemporaryDirectory(prefix="f1_audit_") as tmp_dir:
        tmp_path = Path(tmp_dir)
        await _save_validated_pdf(passport, tmp_path / "passport.pdf", "Passport PDF")
        await _save_validated_pdf(admit_letter, tmp_path / "admit_letter.pdf", "Admit Letter PDF")
        await _save_validated_pdf(bank_statement, tmp_path / "bank_statement.pdf", "Bank Statement PDF")

        initial_state = {
            "docs_dir": str(tmp_path),
            "reference_date": date.today().isoformat(),
            "passport_text": "",
            "admit_text": "",
            "bank_text": "",
            "passport_data": None,
            "admit_data": None,
            "bank_data": None,
            "closing_balance_usd": None,
            "exchange_rate": None,
            "audit_report": None,
        }

        try:
            result = await asyncio.to_thread(graph.invoke, initial_state)
        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail=f"Offline audit pipeline failed: {exc}",
            ) from exc

        passport_data = result.get("passport_data")
        admit_data = result.get("admit_data")
        bank_data = result.get("bank_data")
        audit_report = result.get("audit_report")

        if not all([passport_data, admit_data, bank_data, audit_report]):
            raise HTTPException(
                status_code=500,
                detail="Pipeline completed without all required output structures.",
            )

        bank_payload = {
            **bank_data.model_dump(),
            "closing_balance_usd": result.get("closing_balance_usd"),
            "exchange_rate": result.get("exchange_rate"),
        }

        payload = {
            "reference_date": initial_state["reference_date"],
            "extracted": {
                "passport_data": passport_data.model_dump(),
                "admit_data": admit_data.model_dump(),
                "bank_data": bank_payload,
            },
            "audit_report": audit_report.model_dump(),
        }
        return JSONResponse(content=payload)
