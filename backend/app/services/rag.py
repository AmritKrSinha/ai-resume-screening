"""
Retrieval Augmented Generation (RAG) service for answering questions about resumes
"""
from typing import List, Dict, Any, Optional
import google.generativeai as genai
from app.utils.supabase_client import supabase
from app.services.embeddings import EmbeddingService
import os
import traceback
import math
import time

class RAGService:
    """RAG service for intelligent Q&A about resumes"""
    
    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("❌ GEMINI_API_KEY not found in environment")
        
        # Configure genai
        genai.configure(api_key=self.api_key)
        
        # Don't find models during init - do it lazily when needed
        self._embedding_model = None
        self._text_model = None
        self._llm = None
        self.embedding_service = EmbeddingService()
        
        print("✅ RAG service initialized (models will be loaded on demand)")
    
    def _get_embedding_model(self):
        """Lazy load embedding model"""
        if self._embedding_model is not None:
            return self._embedding_model
            
        print("🔍 Loading embedding model...")
        
        # Try to get models list
        try:
            models = genai.list_models()
            embedding_models = []
            
            for model in models:
                if 'embedContent' in model.supported_generation_methods:
                    embedding_models.append(model.name)
                    print(f"  Found embedding model: {model.name}")
            
            if embedding_models:
                # Use the first available embedding model
                self._embedding_model = embedding_models[0]
                print(f"✅ Using embedding model: {self._embedding_model}")
                return self._embedding_model
                
        except Exception as e:
            print(f"⚠️ Could not list models: {e}")
        
        # Fallback to known models - FIXED MODEL NAMES
        fallback_models = [
            'models/text-embedding-004',  # Correct name
            'models/embedding-001',       # Older model
        ]
        
        for model in fallback_models:
            try:
                # Test the model
                genai.embed_content(
                    model=model,
                    content="test",
                    task_type="retrieval_document"
                )
                self._embedding_model = model
                print(f"✅ Using fallback embedding model: {model}")
                return model
            except Exception as e:
                print(f"  Model {model} failed: {e}")
                continue
        
        # Try one more time with a different approach - using the embedding service directly
        try:
            # Use the embedding service's model finder
            if hasattr(self.embedding_service, 'embedding_model') and self.embedding_service.embedding_model:
                self._embedding_model = self.embedding_service.embedding_model
                print(f"✅ Using embedding service model: {self._embedding_model}")
                return self._embedding_model
        except:
            pass
        
        # Ultimate fallback - this should rarely happen
        self._embedding_model = 'models/text-embedding-004'
        print(f"⚠️ Using default embedding model: {self._embedding_model}")
        return self._embedding_model
    
    def _get_text_model(self):
        """Lazy load text generation model"""
        if self._text_model is not None:
            return self._text_model
            
        print("🔍 Loading text generation model...")
        
        # Try to get models list
        try:
            models = genai.list_models()
            text_models = []
            
            for model in models:
                if 'generateContent' in model.supported_generation_methods:
                    text_models.append(model.name)
                    print(f"  Found text model: {model.name}")
            
            if text_models:
                # Prefer flash models for speed
                preferred = [m for m in text_models if 'flash' in m.lower()]
                if preferred:
                    self._text_model = preferred[0]
                else:
                    self._text_model = text_models[0]
                    
                print(f"✅ Using text model: {self._text_model}")
                return self._text_model
                
        except Exception as e:
            print(f"⚠️ Could not list models: {e}")
        
        # Fallback to known models - FIXED ORDER
        fallback_models = [
            'models/gemini-1.5-flash',
            'models/gemini-1.5-pro',
            'models/gemini-pro',
        ]
        
        for model in fallback_models:
            try:
                # Test the model
                test_llm = genai.GenerativeModel(model)
                test_llm.generate_content("test", generation_config={"max_output_tokens": 10})
                self._text_model = model
                print(f"✅ Using fallback text model: {model}")
                return model
            except Exception as e:
                print(f"  Model {model} failed: {e}")
                continue
        
        # Ultimate fallback
        self._text_model = 'models/gemini-pro'
        print(f"⚠️ Using default text model: {self._text_model}")
        return self._text_model
    
    def _get_llm(self):
        """Lazy load LLM"""
        if self._llm is None:
            model_name = self._get_text_model()
            self._llm = genai.GenerativeModel(model_name)
        return self._llm
    
    async def retrieve_relevant_chunks(
        self, 
        query: str, 
        resume_id: str, 
        top_k: int = 5
    ) -> List[Dict]:
        """
        Retrieve relevant resume chunks for a query
        """
        try:
            print(f"  🔍 Retrieving chunks for query: '{query[:50]}...'")
            
            # Generate query embedding using the embedding service (it already has model selection logic)
            query_embedding = await self.embedding_service.generate_embedding(query)
            
            if not query_embedding or all(v == 0 for v in query_embedding):
                print("  ⚠️ Invalid embedding generated, using fallback")
                # Try simple keyword search as fallback
                return await self._keyword_search_fallback(query, resume_id)
            
            # Search in Supabase using vector similarity
            try:
                result = supabase.rpc(
                    'match_resume_chunks',
                    {
                        'query_embedding': query_embedding,
                        'match_threshold': 0.3,
                        'match_count': top_k
                    }
                ).execute()
                
                chunks = result.data if result.data else []
                print(f"  ✅ Retrieved {len(chunks)} chunks via vector search")
                return chunks
            except Exception as e:
                print(f"  ⚠️ Vector search failed: {e}, trying fallback")
                return await self._keyword_search_fallback(query, resume_id)
            
        except Exception as e:
            print(f"❌ Error retrieving chunks: {e}")
            traceback.print_exc()
            return await self._keyword_search_fallback(query, resume_id)
    
    async def _keyword_search_fallback(self, query: str, resume_id: str, top_k: int = 5) -> List[Dict]:
        """Fallback keyword search when embeddings fail"""
        try:
            print("  🔍 Using keyword search fallback...")
            
            # Get resume chunks
            result = supabase.table('resume_chunks')\
                .select('*')\
                .eq('resume_id', resume_id)\
                .execute()
            
            chunks = result.data if result.data else []
            
            if not chunks:
                return []
            
            # Simple keyword matching
            query_words = set(query.lower().split())
            for chunk in chunks:
                chunk_words = set(chunk['chunk_text'].lower().split())
                common_words = query_words.intersection(chunk_words)
                chunk['similarity'] = len(common_words) / max(len(query_words), 1)
            
            # Sort by similarity
            chunks.sort(key=lambda x: x['similarity'], reverse=True)
            
            print(f"  ✅ Retrieved {min(len(chunks), top_k)} chunks via keyword search")
            return chunks[:top_k]
        except Exception as e:
            print(f"  ⚠️ Keyword search failed: {e}")
            return []
    
    async def generate_answer(
        self, 
        query: str, 
        context_chunks: List[Dict]
    ) -> str:
        """
        Generate answer using LLM with retrieved context
        """
        if not context_chunks:
            return "I cannot find specific information about this in the resume."
        
        try:
            # Get LLM
            llm = self._get_llm()
            
            # Prepare context from chunks
            context_parts = []
            for i, chunk in enumerate(context_chunks[:3]):
                context_parts.append(f"[Resume Section {i+1}]:\n{chunk['chunk_text']}")
            
            context = "\n\n".join(context_parts)
            
            # Create prompt
            prompt = f"""You are an AI assistant helping a recruiter analyze a resume. 
Your task is to answer questions accurately based ONLY on the provided resume context.

{context}

Question: {query}

Instructions:
1. Answer based EXCLUSIVELY on the information in the context above
2. If the answer cannot be found in the context, say "I cannot find information about this in the resume"
3. Be specific and cite relevant parts when possible
4. Keep answers concise but informative

Answer:"""
            
            # Generate response
            generation_config = {
                "temperature": 0.2,
                "top_p": 0.8,
                "max_output_tokens": 1024,
            }
            
            response = llm.generate_content(
                prompt,
                generation_config=generation_config
            )
            
            return response.text
            
        except Exception as e:
            print(f"❌ Error generating answer: {e}")
            traceback.print_exc()
            return self._get_fallback_answer(query, context_chunks)
    
    def _get_fallback_answer(self, query: str, context_chunks: List[Dict]) -> str:
        """Provide fallback answer when LLM fails"""
        try:
            all_text = " ".join([c['chunk_text'] for c in context_chunks[:2]])
            
            if "experience" in query.lower() or "years" in query.lower():
                import re
                years_match = re.search(r'(\d+)\+?\s*years?', all_text, re.IGNORECASE)
                if years_match:
                    return f"Based on the resume, the candidate has {years_match.group(1)} years of experience."
            
            elif "skill" in query.lower():
                skills = []
                common_skills = ['python', 'react', 'node', 'aws', 'docker', 'javascript', 'typescript', 'sql']
                for skill in common_skills:
                    if skill in all_text.lower():
                        skills.append(skill)
                if skills:
                    return f"The candidate has skills in: {', '.join(skills[:5])}."
            
            return "I found relevant information but couldn't generate a proper answer. Please try rephrasing your question."
        except:
            return "I encountered an error processing your question. Please try again."
    
    def safe_float_conversion(self, value: Any) -> float:
        """Safely convert any value to float"""
        try:
            if value is None:
                return 0.0
            
            if isinstance(value, str):
                try:
                    value = float(value)
                except:
                    import re
                    numbers = re.findall(r"(\d+\.?\d*)", value)
                    if numbers:
                        return float(numbers[0])
                    return 0.0
            
            result = float(value)
            if math.isnan(result) or math.isinf(result):
                return 0.0
            return result
        except:
            return 0.0
    
    async def process_question(
        self, 
        query: str, 
        resume_id: str
    ) -> Dict[str, Any]:
        """
        Main RAG pipeline: retrieve context and generate answer
        """
        request_id = str(hash(query + resume_id))[-8:]
        print(f"\n🔍 [{request_id}] Processing question: '{query}'")
        
        try:
            # Step 1: Retrieve relevant chunks
            chunks = await self.retrieve_relevant_chunks(query, resume_id)
            
            if not chunks:
                return {
                    'answer': "I couldn't find any relevant information in the resume to answer your question.",
                    'sources': []
                }
            
            print(f"📚 [{request_id}] Retrieved {len(chunks)} relevant chunks")
            
            # Step 2: Generate answer
            answer = await self.generate_answer(query, chunks)
            
            # Step 3: Format sources
            sources = []
            for i, chunk in enumerate(chunks[:3]):
                try:
                    similarity = chunk.get('similarity', 0)
                    similarity_float = self.safe_float_conversion(similarity)
                    similarity_percent = round(similarity_float * 100, 2)
                    similarity_percent = max(0, min(100, similarity_percent))
                    
                    text = chunk['chunk_text']
                    if len(text) > 200:
                        text = text[:200] + '...'
                    
                    sources.append({
                        'text': text,
                        'similarity': similarity_percent
                    })
                except:
                    sources.append({
                        'text': chunk['chunk_text'][:200] + '...',
                        'similarity': 0.0
                    })
            
            return {
                'answer': answer,
                'sources': sources
            }
            
        except Exception as e:
            print(f"❌ [{request_id}] Error: {e}")
            traceback.print_exc()
            return {
                'answer': "I encountered an error processing your question. Please try again.",
                'sources': []
            }