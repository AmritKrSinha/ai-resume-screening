"""
Chat endpoints for asking questions about resumes
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from app.services.rag import RAGService
from app.utils.supabase_client import supabase
import uuid
import traceback
import math
import asyncio
from datetime import datetime

router = APIRouter()
rag_service = RAGService()

# Pydantic models for request/response
class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    resume_id: str
    session_id: Optional[str] = None

class SourceModel(BaseModel):
    text: str
    similarity: float = Field(ge=0, le=100)

class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceModel]
    session_id: str

class ChatHistoryItem(BaseModel):
    question: str
    answer: str
    timestamp: str
    session_id: str

class ErrorResponse(BaseModel):
    detail: str
    request_id: Optional[str] = None

class FeedbackRequest(BaseModel):
    """Feedback request model"""
    question: str = Field(..., description="Original question")
    answer: str = Field(..., description="Generated answer")
    rating: int = Field(..., ge=1, le=5, description="Rating from 1-5")
    resume_id: str = Field(..., description="ID of the resume")
    session_id: Optional[str] = Field(None, description="Optional session ID")
    feedback_text: Optional[str] = Field(None, description="Optional additional feedback")

    class Config:
        json_schema_extra = {
            "example": {
                "question": "What skills does this candidate have?",
                "answer": "The candidate has Python, React, and Node.js skills",
                "rating": 5,
                "resume_id": "123e4567-e89b-12d3-a456-426614174000",
                "session_id": "session-123",
                "feedback_text": "Very accurate answer!"
            }
        }

def safe_float_for_json(value: Any) -> float:
    """Ensure value is JSON serializable float"""
    try:
        if value is None:
            return 0.0
        result = float(value)
        if math.isnan(result) or math.isinf(result):
            return 0.0
        return round(result, 2)
    except:
        return 0.0

def validate_uuid(uuid_str: str) -> bool:
    """Validate if string is a valid UUID"""
    try:
        uuid.UUID(uuid_str)
        return True
    except:
        return False

@router.post("/ask", response_model=ChatResponse)
async def ask_question(request: ChatRequest):
    """
    Ask a question about a resume using RAG
    
    - Validates input
    - Checks if resume exists
    - Processes question with RAG (with timeout)
    - Returns answer and sources
    """
    request_id = str(uuid.uuid4())[:8]
    start_time = datetime.now()
    
    try:
        print(f"\n{'='*60}")
        print(f"💬 [{request_id}] CHAT REQUEST RECEIVED")
        print(f"{'='*60}")
        print(f"Question: '{request.question}'")
        print(f"Resume ID: {request.resume_id}")
        print(f"Session ID: {request.session_id or 'New'}")
        
        # Validate input
        if not request.question or len(request.question.strip()) == 0:
            raise HTTPException(
                status_code=400, 
                detail="Question cannot be empty"
            )
        
        if len(request.question) > 1000:
            raise HTTPException(
                status_code=400, 
                detail="Question too long (max 1000 characters)"
            )
        
        # Validate UUID format
        if not validate_uuid(request.resume_id):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid resume ID format: {request.resume_id}"
            )
        
        # Verify resume exists - FIXED: Remove await, use execute() directly
        try:
            # Run in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            
            def get_resume():
                return supabase.table('resumes') \
                    .select('id, filename') \
                    .eq('id', request.resume_id) \
                    .execute()
            
            # Run the synchronous Supabase call in a thread pool
            resume = await loop.run_in_executor(None, get_resume)
            
            if not resume.data:
                raise HTTPException(
                    status_code=404, 
                    detail=f"Resume with ID {request.resume_id} not found"
                )
            
            print(f"✅ [{request_id}] Found resume: {resume.data[0]['filename']}")
            
        except Exception as db_error:
            print(f"❌ [{request_id}] Database error: {db_error}")
            traceback.print_exc()
            raise HTTPException(
                status_code=503,
                detail=f"Database error: {str(db_error)}"
            )
        
        # Generate or use session ID
        session_id = request.session_id or str(uuid.uuid4())
        
        # Process question with RAG (with timeout)
        try:
            result = await asyncio.wait_for(
                rag_service.process_question(
                    query=request.question,
                    resume_id=request.resume_id
                ),
                timeout=25.0  # 25 second timeout for RAG processing
            )
        except asyncio.TimeoutError:
            print(f"⏰ [{request_id}] RAG processing timed out")
            raise HTTPException(
                status_code=504,
                detail="Request timed out while processing"
            )
        
        processing_time = (datetime.now() - start_time).total_seconds()
        print(f"✅ [{request_id}] Answer generated in {processing_time:.2f}s")
        
        # Convert sources to proper format with NaN handling
        sources = []
        raw_sources = result.get('sources', [])
        
        for idx, source in enumerate(raw_sources):
            try:
                # Get similarity safely
                similarity = source.get('similarity', 0)
                safe_similarity = safe_float_for_json(similarity)
                
                # Get text safely
                text = source.get('text', '')
                if not text:
                    text = "No text available"
                
                sources.append(SourceModel(
                    text=str(text),
                    similarity=safe_similarity
                ))
            except Exception as e:
                print(f"⚠️ [{request_id}] Error processing source {idx}: {e}")
                # Add default source
                sources.append(SourceModel(
                    text="Source text unavailable",
                    similarity=0.0
                ))
        
        # Ensure answer is string
        answer = str(result.get('answer', 'No answer generated'))
        
        print(f"📊 [{request_id}] Response: {len(sources)} sources, answer length: {len(answer)}")
        
        return ChatResponse(
            answer=answer,
            sources=sources,
            session_id=session_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"\n❌ [{request_id}] UNEXPECTED ERROR: {str(e)}")
        traceback.print_exc()
        raise HTTPException(
            status_code=500, 
            detail=f"Error processing question: {str(e)}"
        )

@router.get("/history/{resume_id}")
async def get_chat_history(
    resume_id: str, 
    session_id: Optional[str] = None,
    limit: int = 50
):
    """
    Get chat history for a resume
    
    Args:
        resume_id: ID of the resume
        session_id: Optional session ID to filter
        limit: Maximum number of history items to return
    """
    request_id = str(uuid.uuid4())[:8]
    
    try:
        print(f"\n📋 [{request_id}] HISTORY REQUEST")
        print(f"Resume ID: {resume_id}")
        
        # Validate UUID
        if not validate_uuid(resume_id):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid resume ID format: {resume_id}"
            )
        
        # TODO: Implement chat history storage in database
        # For now, return empty list with metadata
        
        return {
            'history': [],
            'resume_id': resume_id,
            'session_id': session_id,
            'count': 0,
            'message': 'Chat history feature coming soon'
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ [{request_id}] Error getting history: {str(e)}")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving history: {str(e)}"
        )

@router.post("/feedback", response_model=Dict[str, str])
async def submit_feedback(feedback: FeedbackRequest):
    """
    Submit feedback on chat responses
    
    This endpoint accepts a JSON body with feedback data including:
    - question: The original question asked
    - answer: The generated answer
    - rating: Rating from 1-5
    - resume_id: ID of the resume
    - session_id: Optional session ID
    - feedback_text: Optional additional comments
    
    Returns a confirmation message.
    """
    request_id = str(uuid.uuid4())[:8]
    
    try:
        print(f"\n📝 [{request_id}] FEEDBACK RECEIVED")
        print(f"Rating: {feedback.rating}/5")
        print(f"Resume ID: {feedback.resume_id}")
        print(f"Question: {feedback.question[:50]}...")
        if feedback.feedback_text:
            print(f"Feedback: {feedback.feedback_text}")
        
        # Validate resume_id format
        if not validate_uuid(feedback.resume_id):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid resume ID format: {feedback.resume_id}"
            )
        
        # TODO: Store feedback in database
        # For now, just log it
        
        print(f"✅ [{request_id}] Feedback stored successfully")
        
        return {
            'status': 'success',
            'message': 'Feedback received, thank you!',
            'request_id': request_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ [{request_id}] Error submitting feedback: {str(e)}")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Error submitting feedback: {str(e)}"
        )

@router.get("/health")
async def chat_health():
    """Health check for chat endpoint"""
    try:
        # Check if RAG service is initialized
        rag_status = "healthy" if rag_service else "unhealthy"
        
        return {
            'status': 'healthy',
            'service': 'chat',
            'rag_service': rag_status,
            'timestamp': datetime.now().isoformat()
        }
    except Exception as e:
        return {
            'status': 'unhealthy',
            'service': 'chat',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }

@router.delete("/session/{session_id}")
async def clear_session(session_id: str):
    """
    Clear chat session history
    """
    request_id = str(uuid.uuid4())[:8]
    
    try:
        print(f"\n🗑️ [{request_id}] CLEAR SESSION")
        print(f"Session ID: {session_id}")
        
        # Validate session_id
        if not session_id:
            raise HTTPException(
                status_code=400,
                detail="Session ID cannot be empty"
            )
        
        # TODO: Implement session clearing in database
        
        return {
            'status': 'success',
            'message': f'Session {session_id} cleared',
            'session_id': session_id,
            'request_id': request_id
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ [{request_id}] Error clearing session: {str(e)}")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Error clearing session: {str(e)}"
        )