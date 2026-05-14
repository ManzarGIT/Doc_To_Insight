from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database.db import engine, Base
from routers import upload, analyze, chat

# Create all database tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="GovIntel API", version="1.0.0")

# Allow the frontend (Next.js on port 3000) to talk to the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all route groups
app.include_router(upload.router)
app.include_router(analyze.router)
app.include_router(chat.router)

@app.get("/")
def root():
    return {"message": "GovIntel API is running"}