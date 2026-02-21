"""
Match service for calculating compatibility between resumes and job descriptions
"""
from typing import Dict, Any, List, Set
import numpy as np
from .embeddings import EmbeddingService
import google.generativeai as genai
import os
import re
import json

class MatchService:
    """Service for calculating match between resume and job"""
    
    def __init__(self):
        self.embedding_service = EmbeddingService()
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            print("⚠️ GEMINI_API_KEY not found")
        else:
            genai.configure(api_key=api_key)
            # Updated to correct model
            self.llm = genai.GenerativeModel('models/gemini-1.5-pro')
        print("✅ Match service initialized")
    
    async def calculate_score(self, resume_data: Dict, job_data: Dict) -> Dict[str, Any]:
        """
        Calculate match score between resume and job
        
        Args:
            resume_data: Resume data from database
            job_data: Job description data from database
            
        Returns:
            Dictionary with score, strengths, gaps, insights
        """
        
        print(f"\n📊 Calculating match score...")
        
        # Safely extract skills with proper type handling
        resume_skills_raw = resume_data.get('skills', [])
        job_skills_raw = job_data.get('required_skills', [])
        
        # Handle if skills are strings or lists
        if isinstance(resume_skills_raw, str):
            try:
                resume_skills_raw = json.loads(resume_skills_raw)
            except:
                resume_skills_raw = []
        
        if isinstance(job_skills_raw, str):
            try:
                job_skills_raw = json.loads(job_skills_raw)
            except:
                job_skills_raw = []
        
        # Convert to sets for comparison
        resume_skills: Set[str] = set(resume_skills_raw or [])
        job_skills: Set[str] = set(job_skills_raw or [])
        
        print(f"📋 Resume skills ({len(resume_skills)}): {sorted(resume_skills)[:10]}")
        print(f"📋 Job skills ({len(job_skills)}): {sorted(job_skills)[:10]}")
        
        # Calculate matching skills
        matching_skills = resume_skills.intersection(job_skills)
        
        # 1. Skills match (40% weight)
        if job_skills:
            skills_match = (len(matching_skills) / len(job_skills)) * 100
            print(f"✅ Matching skills ({len(matching_skills)}): {sorted(matching_skills)[:10]}")
        else:
            skills_match = 50.0
        
        # 2. Semantic similarity (30% weight)
        semantic_score = await self.calculate_semantic_similarity(
            str(resume_data.get('raw_text', '') or ''),
            str(job_data.get('content', '') or '')
        )
        
        # 3. Experience match (20% weight)
        experience_raw = resume_data.get('experience_years', 0)
        try:
            if isinstance(experience_raw, str):
                experience_years = float(experience_raw) if experience_raw else 0
            else:
                experience_years = float(experience_raw or 0)
        except:
            experience_years = 0
        
        experience_score = self.calculate_experience_match(
            experience_years,
            str(job_data.get('content', '') or '')
        )
        
        # 4. Education match (10% weight)
        education_score = self.calculate_education_match(
            str(resume_data.get('education', '') or ''),
            str(job_data.get('content', '') or '')
        )
        
        # Calculate weighted score
        final_score = (
            skills_match * 0.4 +
            semantic_score * 0.3 +
            experience_score * 0.2 +
            education_score * 0.1
        )
        
        # Check for NaN
        if np.isnan(final_score):
            print("⚠️ NaN detected in final score, using skills match only")
            final_score = skills_match
        
        final_score = round(final_score, 2)
        
        # Prepare results
        strengths = list(matching_skills)
        gaps = list(job_skills - resume_skills)
        
        # Add experience insight
        if experience_years > 5:
            strengths.append("Extensive experience (>5 years)")
        elif experience_years == 0:
            strengths.append("Entry level candidate")
        
        # Generate insight
        insight = await self.generate_insight(
            final_score, strengths, gaps, resume_data, job_data
        )
        
        return {
            'score': final_score,
            'strengths': strengths[:15],
            'gaps': gaps[:15],
            'insights': insight,
            'breakdown': {
                'skills_match': round(skills_match, 2),
                'semantic_match': round(semantic_score, 2),
                'experience_match': round(experience_score, 2),
                'education_match': round(education_score, 2)
            }
        }
    
    async def calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity between two texts"""
        try:
            if not text1 or not text2:
                print("⚠️ Empty text for semantic similarity")
                return 50.0
            
            emb1 = await self.embedding_service.generate_embedding(text1[:2000])
            emb2 = await self.embedding_service.generate_embedding(text2[:2000])
            
            # Check if embeddings are valid (not all zeros)
            if not emb1 or not emb2 or all(v == 0 for v in emb1) or all(v == 0 for v in emb2):
                print("⚠️ Invalid embeddings received")
                return 50.0
            
            import numpy as np
            similarity = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
            result = float(similarity * 100)
            
            # Check for NaN
            if np.isnan(result):
                print("⚠️ NaN result from similarity calculation")
                return 50.0
                
            return result
        except Exception as e:
            print(f"❌ Error in semantic similarity: {e}")
            return 50.0
    
    def calculate_experience_match(self, resume_years: float, job_text: str) -> float:
        """Calculate experience match"""
        patterns = [
            r'(\d+)\+?\s*years? experience',
            r'experience of (\d+)\+?\s*years?',
            r'minimum of (\d+)\s*years?',
            r'at least (\d+)\s*years?'
        ]
        
        required_years = 0
        for pattern in patterns:
            match = re.search(pattern, job_text, re.IGNORECASE)
            if match:
                try:
                    required_years = float(match.group(1))
                    break
                except:
                    pass
        
        if required_years == 0:
            return 100.0
        
        if resume_years >= required_years:
            return 100.0
        elif resume_years >= required_years * 0.7:
            return 70.0
        else:
            return max(0.0, (resume_years / required_years) * 100)
    
    def calculate_education_match(self, resume_education: str, job_text: str) -> float:
        """Calculate education match"""
        education_levels = {
            'phd': 100, 'doctorate': 100,
            'masters': 90, 'master\'s': 90,
            'bachelors': 80, 'bachelor\'s': 80, 'bs': 80, 'ba': 80,
            'associate': 60,
            'high school': 40
        }
        
        # Check job requirements
        job_edu_level = 0
        job_lower = job_text.lower()
        for edu, level in education_levels.items():
            if edu in job_lower:
                job_edu_level = max(job_edu_level, level)
        
        if job_edu_level == 0:
            return 100.0
        
        # Check resume education
        resume_edu_level = 0
        resume_lower = resume_education.lower()
        for edu, level in education_levels.items():
            if edu in resume_lower:
                resume_edu_level = max(resume_edu_level, level)
        
        if resume_edu_level >= job_edu_level:
            return 100.0
        elif resume_edu_level == 0:
            return 50.0
        else:
            return (resume_edu_level / job_edu_level) * 100
    
    async def generate_insight(self, score: float, strengths: List[str], 
                               gaps: List[str], resume_data: Dict, job_data: Dict) -> str:
        """Generate summary insight"""
        try:
            strengths_text = ', '.join(strengths[:5]) if strengths else 'None'
            gaps_text = ', '.join(gaps[:5]) if gaps else 'None'
            
            prompt = f"""Based on the resume analysis, provide a brief 2-3 sentence professional insight:

Match Score: {score}%
Key Strengths: {strengths_text}
Missing Skills: {gaps_text}

Provide a concise professional insight about this candidate's fit for the role."""
            
            if hasattr(self, 'llm'):
                response = self.llm.generate_content(prompt)
                return response.text
            else:
                return f"Candidate shows {len(strengths)} matching skills with {score}% overall match."
        except Exception as e:
            print(f"Error generating insight: {e}")
            return f"Candidate matches {score}% of requirements with {len(strengths)} matching skills."