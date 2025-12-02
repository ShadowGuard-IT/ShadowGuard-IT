from supabase import create_client, Client
from backend.config import settings
from functools import lru_cache
import logging

logger = logging.getLogger(__name__)

@lru_cache()
def get_supabase() -> Client:
    """Get Supabase client instance with error handling"""
    try:
        client = create_client(
            settings.supabase_url,
            settings.supabase_service_key
        )
        return client
    except Exception as e:
        logger.error(f"Failed to connect to Supabase: {e}")
        raise ConnectionError("Database connection failed")
