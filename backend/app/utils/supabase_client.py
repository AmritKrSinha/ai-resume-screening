"""
Supabase client singleton for database operations
"""
import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

class SupabaseClient:
    """Singleton Supabase client"""
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            url = os.getenv('SUPABASE_URL')
            key = os.getenv('SUPABASE_KEY')
            
            if not url or not key:
                raise ValueError(
                    "Missing Supabase credentials. "
                    "Please check your .env file."
                )
            
            cls._instance._client = create_client(url, key)
            print("✅ Supabase client initialized")
        return cls._instance
    
    @property
    def client(self) -> Client:
        """Get the Supabase client instance"""
        return self._client

# Global instance
supabase = SupabaseClient().client