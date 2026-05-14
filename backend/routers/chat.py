from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database.db import get_db
from database.models import Analysis, ChatMessage
from services.ai_engine import chat_with_document
import json

router = APIRouter(prefix="/api/chat", tags=["chat"])


class ChatRequest(BaseModel):
    file_id:  int
    question: str


@router.post("/")
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    # Get the document's extracted text
    analysis = db.query(Analysis).filter(Analysis.file_id == request.file_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="No analysis found. Please analyze the file first.")

    # Get conversation history for this file
    history = db.query(ChatMessage)\
                .filter(ChatMessage.file_id == request.file_id)\
                .order_by(ChatMessage.created_at)\
                .all()
    history_list = [{"role": m.role, "content": m.content} for m in history]

    # Save the user's message
    db.add(ChatMessage(file_id=request.file_id, role="user", content=request.question))
    db.commit()

    # Ask Claude
    answer = chat_with_document(request.question, analysis.raw_text, history_list)

    # Save Claude's response
    db.add(ChatMessage(file_id=request.file_id, role="assistant", content=answer))
    db.commit()

    return {"answer": answer}


@router.get("/history/{file_id}")
def get_history(file_id: int, db: Session = Depends(get_db)):
    messages = db.query(ChatMessage)\
                 .filter(ChatMessage.file_id == file_id)\
                 .order_by(ChatMessage.created_at)\
                 .all()
    return [{"role": m.role, "content": m.content} for m in messages]