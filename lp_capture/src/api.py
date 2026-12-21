import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
from .database import SessionLocal, get_db
from .models import MusicEntry

app = FastAPI(title="LP Capture Media API")

# Dependency to get a database session
def get_db_dependency():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/records", response_model=List[dict])
def list_records(db: Session = Depends(get_db_dependency)):
    """List all music entries from the database."""
    records = db.query(MusicEntry).all()
    return records

@app.get("/records/{record_id}", response_model=dict)
def get_record(record_id: int, db: Session = Depends(get_db_dependency)):
    """Get details for a specific record."""
    record = db.query(MusicEntry).filter(MusicEntry.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    return record

@app.get("/stream/{record_id}")
def stream_record(record_id: int, db: Session = Depends(get_db_dependency)):
    """Stream the audio file for a given record ID."""
    record = db.query(MusicEntry).filter(MusicEntry.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    
    if not record.file_path or not os.path.exists(record.file_path):
        raise HTTPException(status_code=404, detail=f"File not found at {record.file_path}")
    
    return FileResponse(path=record.file_path)
