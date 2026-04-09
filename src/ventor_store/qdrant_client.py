from qdrant_client import QdrantClient
from src.config import settings
import os
from src.utils.logging import setup_logging

logger = setup_logging()

class QdrantClientWrapper:
    def __init__(self):
        self.client = QdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT,
            api_key=os.getenv("QDRANT_API_KEY") # If using API key auth
        )
        logger.info(f"Qdrant client initialized for {settings.QDRANT_HOST}:{settings.QDRANT_PORT}")

    def get_client(self):
        return self.client

# Singleton pattern for easy access
qdrant_wrapper = QdrantClientWrapper()
