from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from database.db import get_db
from database.models import UploadedFile, Analysis
from services.parser import parse_file
from services.ai_engine import (
    summarize_document,
    generate_insights,
    generate_kpis,
    generate_chart_configs
)
import json

router = APIRouter(prefix="/api/analyze", tags=["analyze"])


def run_analysis(file_id: int, db: Session):
    """Background task: parse file, run AI, save results."""
    db_file = db.query(UploadedFile).filter(UploadedFile.id == file_id).first()
    if not db_file:
        return

    db_file.status = "processing"
    db.commit()

    try:
        # Step 1: Parse the file
        parsed = parse_file(db_file.file_path, db_file.file_type)
        text   = parsed["text"]
        tables = parsed["tables"]

        # Step 2: Run all AI tasks
        summary  = summarize_document(text, db_file.filename)
        insights = generate_insights(text, tables)
        kpis     = generate_kpis(text, tables)
        charts   = generate_chart_configs(text, tables)

        # Step 3: Save results
        analysis = Analysis(
            file_id    = file_id,
            summary    = summary,
            insights   = json.dumps(insights),
            chart_data = json.dumps(charts),
            kpis       = json.dumps(kpis),
            raw_text   = text[:50000]   # store up to 50k chars for chat
        )
        db.add(analysis)
        db_file.status = "done"
        db.commit()

    except Exception as e:
        db_file.status = "error"
        db.commit()
        print(f"Analysis error for file {file_id}: {e}")


@router.post("/{file_id}")
def analyze_file(file_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Start analysis in the background so the API responds immediately."""
    db_file = db.query(UploadedFile).filter(UploadedFile.id == file_id).first()
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")

    background_tasks.add_task(run_analysis, file_id, db)
    return {"message": "Analysis started", "file_id": file_id}


@router.get("/{file_id}")
def get_analysis(file_id: int, db: Session = Depends(get_db)):
    """Get the analysis results for a file."""
    db_file = db.query(UploadedFile).filter(UploadedFile.id == file_id).first()
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")

    if db_file.status != "done":
        return {"status": db_file.status, "ready": False}

    analysis = db.query(Analysis).filter(Analysis.file_id == file_id).first()
    if not analysis:
        return {"status": "error", "ready": False}

    return {
        "status":    "done",
        "ready":     True,
        "summary":   analysis.summary,
        "insights":  json.loads(analysis.insights  or "[]"),
        "kpis":      json.loads(analysis.kpis      or "[]"),
        "charts":    json.loads(analysis.chart_data or "[]"),
    }