from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.responses import JSONResponse
from src.config import settings
from src.services.rag_service import RAGService
from src.utils.logging import setup_logging
import os

# Initialize Logger
logger = setup_logging()

# Initialize Services
rag_service = RAGService()
app = FastAPI(
    title=settings.APP_NAME,
    description="RAG Backend for Product Chatbot"
)

# --- RAG Indexing Endpoint ---
@app.post("/index/upload", status_code=200)
async def upload_and_index(files: list[UploadFile] = File(...)):
    """
    Uploads multiple PDF/Text files, processes them, and indexes them into Qdrant.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files provided for indexing.")

    file_paths = []
    # Ensure the uploads directory exists
    os.makedirs("uploads", exist_ok=True)

    for file in files:
        file_path = f"./uploads/{file.filename}"
        file_paths.append(file_path)
        
        # Save the file temporarily
        with open(file_path, "wb") as buffer:
            buffer.write(await file.read())
            buffer.write(await file.read())

    logger.info(f"Received files: {file_paths}")
    
    try:
        # Execute the RAG pipeline
        rag_service.load_and_index_documents(file_paths)
        return JSONResponse(content={
            "message": f"Successfully indexed {len(file_paths)} documents.",
            "status": "success"
        })
    except Exception as e:
        logger.error(f"Indexing failed: {e}")
        raise HTTPException(status_code=500, detail=f"Indexing failed: {e}")

# --- Chatbot Query Endpoint ---
@app.post("/chat", response_model=dict)
async def chat_query(query: str):
    """
    Processes a user query, retrieves context, and generates an answer.
    """
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    logger.info(f"Received query: {query}")
    
    try:
        # 1. Retrieval
        context = rag_service.retrieve_context(query=query, k=7)
        
        if not context:
            return JSONResponse(status_code=200, content={"answer": "Sorry, I could not find specific information related to that query in the current context."})

        # 2. Generation (Simulated)
        final_answer = rag_service.generate_answer(query, context)
        
        return {
            "query": query,
            "context_used_count": len(context),
            "answer": final_answer
        }

    except Exception as e:
        logger.error(f"Chat query failed: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {e}")

# To run this FastAPI app, use a command like:
# uvicorn src.app:app --host 0.0.0.0 --port 8000
# Ensure the 'uploads' directory exists before starting the server.
os.makedirs("uploads", exist_ok=True)
