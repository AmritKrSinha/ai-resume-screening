"""
Pydantic models/schemas for data validation
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid

# Resume models
class ResumeBase(BaseModel):
    filename: str
    file_url: Optional[str] = None
    skills: List[str] = []
    experience_years: float = 0

class ResumeCreate(ResumeBase):
    raw_text: str

class Resume(ResumeBase):
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Job Description models
class JobDescriptionBase(BaseModel):
    filename: str
    required_skills: List[str] = []

class JobDescriptionCreate(JobDescriptionBase):
    content: str
    embedding: List[float]

class JobDescription(JobDescriptionBase):
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Chat models
class ChatQuestion(BaseModel):
    question: str = Field(..., min_length=1, max_length=500)
    resume_id: str
    session_id: Optional[str] = None

class ChatSource(BaseModel):
    text: str
    similarity: float

class ChatAnswer(BaseModel):
    answer: str
    sources: List[ChatSource]
    session_id: str

# Match models
class MatchRequest(BaseModel):
    resume_id: str
    job_id: str

class MatchBreakdown(BaseModel):
    skills_match: float
    semantic_match: float
    experience_match: float
    education_match: float

class MatchResponse(BaseModel):
    match_id: str
    score: float
    strengths: List[str]
    gaps: List[str]
    insights: str
    breakdown: MatchBreakdown

# Upload models
class UploadResponse(BaseModel):
    id: str
    filename: str
    skills: List[str]
    preview: str
    status: str = "processing"