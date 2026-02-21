"""
Embedding generation service using Google Gemini
"""
import os
import google.generativeai as genai
from typing import List
import re
from dotenv import load_dotenv

load_dotenv()

class EmbeddingService:
    """Service for generating text embeddings using Gemini"""
    
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("❌ GEMINI_API_KEY not found in environment")
        
        genai.configure(api_key=api_key)
        
        # Try different embedding models - update these based on list_models.py output
        self.possible_embedding_models = [
            'models/embedding-001',           # Older but often available
            'models/text-embedding-004',       # Newer model
            'models/embedding-gecko-001',      # Another option
        ]
        self.embedding_model = self.find_valid_embedding_model()
        self.embedding_dim = 768
        print(f"✅ Embedding service initialized with model: {self.embedding_model}")
    
    def find_valid_embedding_model(self):
        """Find a valid embedding model"""
        for model_name in self.possible_embedding_models:
            try:
                # Test the model
                genai.embed_content(
                    model=model_name,
                    content="test",
                    task_type="retrieval_document"
                )
                print(f"✅ Found working embedding model: {model_name}")
                return model_name
            except:
                continue
        # Fallback to a safe default
        print("⚠️ Using default embedding model")
        return 'models/embedding-001'
    
    async def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        """
        try:
            if not text or len(text.strip()) == 0:
                print("⚠️ Empty text provided for embedding")
                return [0.0] * self.embedding_dim
            
            # Truncate if too long
            if len(text) > 5000:
                text = text[:5000]
            
            # Generate embedding
            result = genai.embed_content(
                model=self.embedding_model,
                content=text,
                task_type="retrieval_document"
            )
            
            embedding = result['embedding']
            print(f"  ✅ Generated embedding with dimension: {len(embedding)}")
            return embedding
            
        except Exception as e:
            print(f"❌ Error generating embedding: {e}")
            return [0.0] * self.embedding_dim
    
    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        embeddings = []
        for i, text in enumerate(texts):
            print(f"  Generating embedding {i+1}/{len(texts)}...")
            embedding = await self.generate_embedding(text)
            embeddings.append(embedding)
        return embeddings
    
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks"""
        if not text:
            return []
            
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        chunks = []
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            words = sentence.split()
            sentence_length = len(words)
            
            if current_length + sentence_length <= chunk_size:
                current_chunk.append(sentence)
                current_length += sentence_length
            else:
                if current_chunk:
                    chunks.append('. '.join(current_chunk) + '.')
                
                if overlap > 0 and len(current_chunk) > 0:
                    overlap_words = 0
                    overlap_sentences = []
                    for sent in reversed(current_chunk):
                        sent_words = len(sent.split())
                        if overlap_words + sent_words <= overlap:
                            overlap_sentences.insert(0, sent)
                            overlap_words += sent_words
                        else:
                            break
                    current_chunk = overlap_sentences + [sentence]
                    current_length = overlap_words + sentence_length
                else:
                    current_chunk = [sentence]
                    current_length = sentence_length
        
        if current_chunk:
            chunks.append('. '.join(current_chunk) + '.')
        
        return chunks