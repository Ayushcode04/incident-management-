import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class VectorStore:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(
            model=settings.OPENAI_EMBEDDING_MODEL,
            openai_api_key=settings.OPENAI_API_KEY
        )
        self.vector_store = None
        self._initialize_store()
    
    def _initialize_store(self):
        if settings.CHROMA_HOST and settings.CHROMA_PORT:
            client = chromadb.HttpClient(
                host=settings.CHROMA_HOST,
                port=settings.CHROMA_PORT
            )
        else:
            client = chromadb.PersistentClient(
                path=settings.CHROMA_PERSIST_DIR
            )
        
        self.vector_store = Chroma(
            client=client,
            collection_name="incidents_kb",
            embedding_function=self.embeddings
        )
        logger.info("Vector store initialized")
    
    def add_documents(self, texts: list[str], metadatas: list[dict], ids: list[str]):
        self.vector_store.add_texts(
            texts=texts,
            metadatas=metadatas,
            ids=ids
        )
        logger.info(f"Added {len(texts)} documents to vector store")
    
    def similarity_search(self, query: str, k: int = 5) -> list:
        results = self.vector_store.similarity_search_with_score(query, k=k)
        return results
    
    def get_store(self):
        return self.vector_store


vector_store = VectorStore()
