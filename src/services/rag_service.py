from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains import  LLMChain
from langchain_community.llms import Ollama
from src.ventor_store.qdrant_client import qdrant_wrapper 
from src.utils.logging import setup_logging
import os
from typing import Optional

logger = setup_logging()

class RAGService:
    def __init__(self, collection_name: str = "product_docs"):
        # 1. Embeddings (Sentence Transformers)
        self.embedding_function = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            # Ensure environment variables for API keys are set if needed
            # e.g., HUGGINGFACE_HUB_TOKEN if using a private repo
        )

        # 2. Vector Store
        self.collection_name = collection_name
        self.vector_store = qdrant_wrapper.get_client()

        # 3. LLM
        # Note: Update the model name as qwen3.5:4b likely doesn't exist in Ollama yet
        self.llm = Ollama(model="qwen3.5:7b") 

        # 4. Prompt
        self.prompt_template = PromptTemplate(
            input_variables=["context", "question"],
            template="Answer the following question based on context: \n{question}\n\nContext:\n{context}\n"
        )
        self.chain = LLMChain(llm=self.llm, prompt=self.prompt_template)

    def load_and_index_documents(self, file_paths: list[str]) -> bool:
        all_documents = []
        logger.info(f"Loading documents from {len(file_paths)} files")

        try:
            for path in file_paths:
                try:
                    # Check extension (case-insensitive)
                    if path.lower().endswith('.pdf'):
                        loader = PyPDFLoader(path)
                    elif path.lower().endswith('.txt'):
                        loader = TextLoader(path, encoding='utf-8')
                    else:
                        logger.warning(f"Unsupported file format: {path}")
                        continue

                    documents = loader.load()
                    all_documents.extend(documents)
                except Exception as e:
                    logger.error(f"Error loading {path}: {e}")
                    continue
        except FileNotFoundError:
            logger.error("No files found.")
            return False

        if not all_documents:
            logger.warning("No documents loaded.")
            return False

        # 5. Splitting
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        chunks = text_splitter.split_documents(all_documents)

        logger.info(f"Splitting {len(all_documents)} pages into {len(chunks)} chunks.")

        # 6. Index
        if not self.vector_store.collection_exists(self.collection_name):
            self.vector_store.recreate_collection(
                collection_name=self.collection_name,
                vectors_config={
                    "size": 384,
                    "distance": "Cosine"
                }
            )

        # Note: Ensure chunk metadata is available in payload if needed later
        self.vector_store.add(
            collection_name=self.collection_name,
            documents=chunks,
            embeddings=self.embedding_function.embed_documents(
                [doc.page_content for doc in chunks]
            )
        )
        
        logger.info("Indexing complete.")
        return True

    def retrieve_context(self, query: str, k: int = 5) -> list[str]:
        # Ensure query is string
        query_embedding = self.embedding_function.embed_query(query)

        results = self.vector_store.search(
            collection_name=self.collection_name,
            query_vector=query_embedding,
            limit=k
        )

        # Safely get text
        retrieved_context = []
        for result in results:
            text = result.payload.get("text")
            if text:
                retrieved_context.append(text)
            else:
                retrieved_context.append("No text found")
        return retrieved_context

    def generate_answer(self, query: str, context: list[str]) -> str:
        context_string = "\n\n".join(context)
        
        prompt = PromptTemplate(
            input_variables=["context", "question"],
            template="Answer the following question based ONLY on the provided context.\n\nContext: {context}\nQuestion: {question}"
        )

        # Run the chain
        response = self.chain.run(context_string, query)
        return response
