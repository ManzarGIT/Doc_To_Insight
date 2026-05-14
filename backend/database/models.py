from sqlalchemy import Column, Integer, String, Text, DateTime, Float
from sqlalchemy.sql import func
from .db import Base

class UploadedFile(Base):
    __tablename__ = "uploaded_files"

    id          = Column(Integer, primary_key=True, index=True)
    filename    = Column(String, nullable=False)
    file_type   = Column(String, nullable=False)   # pdf, xlsx, csv, json, docx
    file_path   = Column(String, nullable=False)
    file_size   = Column(Integer)                  # bytes
    status      = Column(String, default="uploaded")  # uploaded | processing | done | error
    created_at  = Column(DateTime(timezone=True), server_default=func.now())


class Analysis(Base):
    __tablename__ = "analyses"

    id          = Column(Integer, primary_key=True, index=True)
    file_id     = Column(Integer, nullable=False)
    summary     = Column(Text)                     # AI-generated summary
    insights    = Column(Text)                     # JSON string of insight cards
    chart_data  = Column(Text)                     # JSON string of chart configs
    kpis        = Column(Text)                     # JSON string of KPI cards
    raw_text    = Column(Text)                     # extracted text from doc
    created_at  = Column(DateTime(timezone=True), server_default=func.now())


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id          = Column(Integer, primary_key=True, index=True)
    file_id     = Column(Integer, nullable=False)
    role        = Column(String, nullable=False)   # user | assistant
    content     = Column(Text, nullable=False)
    created_at  = Column(DateTime(timezone=True), server_default=func.now())