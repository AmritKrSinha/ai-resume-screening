"""
Match endpoints for calculating resume-job compatibility
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any
from app.services.matcher import MatchService
from app.utils.supabase_client import supabase
import uuid
import traceback
import json
import numpy as np

router = APIRouter()
matcher = MatchService()

class MatchRequest(BaseModel):
    resume_id: str = Field(..., description="UUID of the resume")
    job_id: str = Field(..., description="UUID of the job description")

class MatchResponse(BaseModel):
    match_id: str
    score: float
    strengths: List[str]
    gaps: List[str]
    insights: str
    breakdown: Dict[str, float]

@router.post("/score", response_model=MatchResponse)
async def calculate_match(request: MatchRequest):
    """Calculate match score between resume and job description"""
    request_id = str(uuid.uuid4())[:8]
    
    try:
        print(f"\n{'='*60}")
        print(f"🔍 [{request_id}] MATCH REQUEST RECEIVED")
        print(f"{'='*60}")
        print(f"📥 Resume ID: {request.resume_id}")
        print(f"📥 Job ID: {request.job_id}")
        
        # Validate UUID format
        try:
            uuid.UUID(request.resume_id)
            uuid.UUID(request.job_id)
        except ValueError as e:
            raise HTTPException(400, f"Invalid ID format: {str(e)}")
        
        # Get resume from database
        print(f"\n📤 [{request_id}] Fetching resume...")
        resume_result = supabase.table('resumes').select('*').eq('id', request.resume_id).execute()
        
        if not resume_result.data:
            raise HTTPException(404, f"Resume with ID {request.resume_id} not found")
        
        resume_data = resume_result.data[0]
        print(f"✅ [{request_id}] Found resume: {resume_data.get('filename', 'Unknown')}")
        print(f"📊 Resume skills: {len(resume_data.get('skills', []))}")
        
        # Get job from database
        print(f"\n📤 [{request_id}] Fetching job...")
        job_result = supabase.table('job_descriptions').select('*').eq('id', request.job_id).execute()
        
        if not job_result.data:
            raise HTTPException(404, f"Job with ID {request.job_id} not found")
        
        job_data = job_result.data[0]
        print(f"✅ [{request_id}] Found job: {job_data.get('filename', 'Unknown')}")
        print(f"📊 Job skills: {len(job_data.get('required_skills', []))}")
        
        # Calculate match score
        print(f"\n🔄 [{request_id}] Calculating match score...")
        result = await matcher.calculate_score(resume_data, job_data)
        
        # Check for NaN score
        if result['score'] is None or str(result['score']) == 'nan' or np.isnan(result['score']):
            print(f"⚠️ [{request_id}] NaN score detected, using fallback")
            result['score'] = 50.0
            result['breakdown']['skills_match'] = 50.0
            result['breakdown']['semantic_match'] = 50.0
            result['breakdown']['experience_match'] = 50.0
            result['breakdown']['education_match'] = 50.0

        print(f"✅ [{request_id}] Match calculated: {result['score']}%")
        
        # Prepare data for database - try different formats
        match_data = {
            'resume_id': request.resume_id,
            'job_id': request.job_id,
            'match_score': float(result['score']),
            'strengths': result['strengths'],
            'gaps': result['gaps'],
            'insights': str(result['insights'] or "")
        }
        
        print(f"\n📦 [{request_id}] Storing match data:")
        print(f"   Score: {match_data['match_score']}")
        print(f"   Strengths ({len(result['strengths'])}): {result['strengths'][:5]}")
        print(f"   Gaps ({len(result['gaps'])}): {result['gaps'][:5]}")
        
        # Try different formats until one works
        formats_tried = []
        
        # Format 1: Python lists (native)
        try:
            formats_tried.append("Python lists")
            stored = supabase.table('matches').insert(match_data).execute()
            if stored.data:
                match_id = stored.data[0]['id']
                print(f"✅ [{request_id}] Success with Python lists! ID: {match_id}")
                
                return {
                    'match_id': match_id,
                    'score': float(result['score']),
                    'strengths': result['strengths'],
                    'gaps': result['gaps'],
                    'insights': result['insights'],
                    'breakdown': {
                        'skills_match': float(result['breakdown']['skills_match']),
                        'semantic_match': float(result['breakdown']['semantic_match']),
                        'experience_match': float(result['breakdown']['experience_match']),
                        'education_match': float(result['breakdown']['education_match'])
                    }
                }
        except Exception as e:
            print(f"❌ [{request_id}] Format 1 failed: {e}")
        
        # Format 2: JSON strings
        try:
            formats_tried.append("JSON strings")
            match_data_json = {
                'resume_id': request.resume_id,
                'job_id': request.job_id,
                'match_score': float(result['score']),
                'strengths': json.dumps(result['strengths']),
                'gaps': json.dumps(result['gaps']),
                'insights': str(result['insights'] or "")
            }
            stored = supabase.table('matches').insert(match_data_json).execute()
            if stored.data:
                match_id = stored.data[0]['id']
                print(f"✅ [{request_id}] Success with JSON strings! ID: {match_id}")
                
                return {
                    'match_id': match_id,
                    'score': float(result['score']),
                    'strengths': result['strengths'],
                    'gaps': result['gaps'],
                    'insights': result['insights'],
                    'breakdown': {
                        'skills_match': float(result['breakdown']['skills_match']),
                        'semantic_match': float(result['breakdown']['semantic_match']),
                        'experience_match': float(result['breakdown']['experience_match']),
                        'education_match': float(result['breakdown']['education_match'])
                    }
                }
        except Exception as e:
            print(f"❌ [{request_id}] Format 2 failed: {e}")
        
        # Format 3: Empty lists
        try:
            formats_tried.append("Empty lists")
            match_data_empty = {
                'resume_id': request.resume_id,
                'job_id': request.job_id,
                'match_score': float(result['score']),
                'strengths': [],
                'gaps': [],
                'insights': str(result['insights'] or "")
            }
            stored = supabase.table('matches').insert(match_data_empty).execute()
            if stored.data:
                match_id = stored.data[0]['id']
                print(f"✅ [{request_id}] Success with empty lists! ID: {match_id}")
                
                return {
                    'match_id': match_id,
                    'score': float(result['score']),
                    'strengths': result['strengths'],
                    'gaps': result['gaps'],
                    'insights': result['insights'],
                    'breakdown': {
                        'skills_match': float(result['breakdown']['skills_match']),
                        'semantic_match': float(result['breakdown']['semantic_match']),
                        'experience_match': float(result['breakdown']['experience_match']),
                        'education_match': float(result['breakdown']['education_match'])
                    }
                }
        except Exception as e:
            print(f"❌ [{request_id}] Format 3 failed: {e}")
        
        # If all formats failed
        raise HTTPException(500, f"All insert formats failed. Tried: {formats_tried}")
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"\n❌ [{request_id}] ERROR: {str(e)}")
        traceback.print_exc()
        raise HTTPException(500, f"Error calculating match: {str(e)}")

@router.get("/debug/{resume_id}/{job_id}")
async def debug_match(resume_id: str, job_id: str):
    """Debug endpoint to check data"""
    try:
        debug_info = {
            "resume_id": resume_id,
            "job_id": job_id,
            "resume_exists": False,
            "job_exists": False
        }
        
        # Check resume
        resume = supabase.table('resumes').select('id, filename, skills').eq('id', resume_id).execute()
        if resume.data:
            debug_info["resume_exists"] = True
            debug_info["resume_filename"] = resume.data[0]['filename']
            debug_info["resume_skills_count"] = len(resume.data[0].get('skills', []))
        
        # Check job
        job = supabase.table('job_descriptions').select('id, filename, required_skills').eq('id', job_id).execute()
        if job.data:
            debug_info["job_exists"] = True
            debug_info["job_filename"] = job.data[0]['filename']
            debug_info["job_skills_count"] = len(job.data[0].get('required_skills', []))
        
        return debug_info
        
    except Exception as e:
        return {"error": str(e)}

@router.get("/{match_id}")
async def get_match(match_id: str):
    """Get match details by ID"""
    try:
        result = supabase.table('matches').select('*').eq('id', match_id).execute()
        if not result.data:
            raise HTTPException(404, f"Match {match_id} not found")
        return result.data[0]
    except Exception as e:
        raise HTTPException(500, str(e))