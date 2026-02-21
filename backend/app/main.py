"""
Main FastAPI application for Resume Screener
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
import os

# Import routers
from app.routes import upload, chat, match

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="Resume Screener API",
    description="AI-powered resume screening tool with RAG",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS - UPDATED with more options
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Include routers
app.include_router(upload.router, prefix="/api/upload", tags=["Upload"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(match.router, prefix="/api/match", tags=["Match"])

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Resume Screener API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "docs": "/docs",
            "upload_resume": "POST /api/upload/resume",
            "upload_job": "POST /api/upload/job",
            "ask_question": "POST /api/chat/ask",
            "calculate_match": "POST /api/match/score"
        }
    }

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": "2024-01-01",
        "python_version": os.sys.version
    }

# Error handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    return JSONResponse(
        status_code=500,
        content={
            "message": "An internal error occurred",
            "error": str(exc)
        }
    )