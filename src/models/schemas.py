from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class QueryRequest(BaseModel):
    query: str

class ChatMessage(BaseModel):
    role: str
    content: str

class QueryResponse(BaseModel):
    query: str
    results: List[str]
    generation: str
    query_time: Optional[datetime] = None

class ChatResponse(BaseModel):
    message: str
    metadata: Optional[dict] = None

# Response Models
class HealthCheckResponse(BaseModel):
    status: str
    service: str

# Example Model for RAG Service
class RAGResponse(BaseModel):
    vector_store_results: List[str]
    generated_content: str
    query: str
