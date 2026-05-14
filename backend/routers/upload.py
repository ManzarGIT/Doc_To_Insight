import os
import shutil
import uuid
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from database.db import get_db
from database.models import UploadedFile
from dotenv import load_dotenv

load_dotenv()

router = APIRouter(prefix="/api/upload", tags=["upload"])
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf", "xlsx", "xls", "csv", "json", "docx"}


@router.post("/")
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    # Check file type
    ext = file.filename.split(".")[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"File type '.{ext}' not supported.")

    # Save with a unique name so files don't overwrite each other
    unique_name = f"{uuid.uuid4().hex}_{file.filename}"
    file_path   = os.path.join(UPLOAD_DIR, unique_name)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    file_size = os.path.getsize(file_path)

    # Save record to database
    db_file = UploadedFile(
        filename  = file.filename,
        file_type = ext,
        file_path = file_path,
        file_size = file_size,
        status    = "uploaded"
    )
    db.add(db_file)
    db.commit()
    db.refresh(db_file)

    return {
        "id":        db_file.id,
        "filename":  db_file.filename,
        "file_type": db_file.file_type,
        "file_size": db_file.file_size,
        "status":    db_file.status
    }


@router.get("/files")
def list_files(db: Session = Depends(get_db)):
    """Return all uploaded files."""
    files = db.query(UploadedFile).order_by(UploadedFile.created_at.desc()).all()
    return [{"id": f.id, "filename": f.filename, "file_type": f.file_type,
             "file_size": f.file_size, "status": f.status} for f in files]