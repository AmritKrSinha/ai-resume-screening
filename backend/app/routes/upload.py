"""
Upload endpoints for resumes and job descriptions
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from typing import Optional
import uuid
from app.services.parser import PDFParser
from app.services.embeddings import EmbeddingService
from app.utils.supabase_client import supabase

router = APIRouter()
parser = PDFParser()
embedding_service = EmbeddingService()

@router.post("/resume")
async def upload_resume(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
):
    """
    Upload and process a resume PDF
    
    - Accepts PDF file
    - Extracts text
    - Identifies skills and experience
    - Stores in database
    - Processes chunks in background
    """
    try:
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=400, 
                detail="Only PDF files are supported"
            )
        
        print(f"📄 Processing resume: {file.filename}")
        
        # Read file content
        content = await file.read()
        
        # Check file size (max 10MB)
        if len(content) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=400, 
                detail="File size too large (max 10MB)"
            )
        
        # Extract text from PDF
        text = await parser.extract_text(content)
        if not text:
            raise HTTPException(
                status_code=400, 
                detail="Could not extract text from PDF"
            )
        
        # Extract sections and skills
        sections = parser.extract_sections(text)
        skills = parser.extract_skills(text)
        experience = parser.estimate_experience(text)
        
        # Upload to Supabase Storage
        file_path = f"resumes/{uuid.uuid4()}-{file.filename}"
        supabase.storage.from_("resumes").upload(
            file_path,
            content
        )
        
        # Get public URL
        file_url = supabase.storage.from_("resumes").get_public_url(file_path)
        
        # Store in database
        resume_data = {
            'filename': file.filename,
            'file_url': file_url,
            'raw_text': text[:10000],  # Store first 10000 chars
            'skills': skills,
            'experience_years': experience,
            'education': sections['education']
        }
        
        result = supabase.table('resumes').insert(resume_data).execute()
        resume_id = result.data[0]['id']
        
        print(f"✅ Resume stored with ID: {resume_id}")
        
        # Process chunks in background
        if background_tasks:
            background_tasks.add_task(
                process_resume_chunks,
                resume_id,
                text
            )
        
        return {
            'id': resume_id,
            'filename': file.filename,
            'skills': skills[:20],  # Return top 20 skills
            'experience_years': experience,
            'sections': {
                'education_count': len(sections['education']),
                'experience_count': len(sections['experience']),
                'skills_count': len(skills)
            },
            'preview': text[:500] + '...' if len(text) > 500 else text,
            'status': 'processing'
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in upload_resume: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Internal server error: {str(e)}"
        )

@router.post("/job")
async def upload_job(file: UploadFile = File(...)):
    """
    Upload and process a job description PDF
    
    - Accepts PDF file
    - Extracts text
    - Identifies required skills
    - Stores in database
    """
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=400, 
                detail="Only PDF files are supported"
            )
        
        print(f"📄 Processing job description: {file.filename}")
        
        content = await file.read()
        
        if len(content) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=400, 
                detail="File size too large (max 10MB)"
            )
        
        text = await parser.extract_text(content)
        
        if not text:
            raise HTTPException(
                status_code=400, 
                detail="Could not extract text from PDF"
            )
        
        # Extract required skills
        skills = parser.extract_skills(text)
        
        # Generate embedding for the job description
        embedding = await embedding_service.generate_embedding(text[:5000])
        
        # Store in database
        job_data = {
            'filename': file.filename,
            'content': text[:10000],
            'required_skills': skills,
            'embedding': embedding
        }
        
        result = supabase.table('job_descriptions').insert(job_data).execute()
        job_id = result.data[0]['id']
        
        print(f"✅ Job description stored with ID: {job_id}")
        
        return {
            'id': job_id,
            'filename': file.filename,
            'required_skills': skills[:20],
            'preview': text[:500] + '...' if len(text) > 500 else text
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in upload_job: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Internal server error: {str(e)}"
        )

async def process_resume_chunks(resume_id: str, text: str):
    """
    Background task to process resume into chunks and generate embeddings
    
    Args:
        resume_id: ID of the resume
        text: Full resume text
    """
    try:
        print(f"🔄 Processing chunks for resume {resume_id}...")
        
        # Chunk the text
        chunks = embedding_service.chunk_text(text)
        print(f"  Created {len(chunks)} chunks")
        
        # Generate embeddings for chunks
        embeddings = await embedding_service.generate_embeddings(chunks)
        
        # Store chunks with embeddings
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            chunk_data = {
                'resume_id': resume_id,
                'chunk_text': chunk,
                'embedding': embedding,
                'chunk_index': i
            }
            supabase.table('resume_chunks').insert(chunk_data).execute()
            
            if (i + 1) % 10 == 0:
                print(f"  Stored {i + 1}/{len(chunks)} chunks")
        
        print(f"✅ Completed processing {len(chunks)} chunks for resume {resume_id}")
        
    except Exception as e:
        print(f"❌ Error processing chunks: {str(e)}")

@router.get("/status/{resume_id}")
async def get_upload_status(resume_id: str):
    """
    Check if resume processing is complete
    
    Args:
        resume_id: ID of the resume
        
    Returns:
        Status of chunk processing
    """
    try:
        # Count chunks for this resume
        result = supabase.table('resume_chunks') \
            .select('*', count='exact') \
            .eq('resume_id', resume_id) \
            .execute()
        
        chunk_count = result.count if hasattr(result, 'count') else len(result.data)
        
        return {
            'resume_id': resume_id,
            'chunks_processed': chunk_count,
            'complete': chunk_count > 0
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error checking status: {str(e)}"
        )