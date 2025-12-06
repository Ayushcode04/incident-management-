import os
from pathlib import Path
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from app.config import settings
from app.rag.vector_store import vector_store
import logging

logger = logging.getLogger(__name__)


class KnowledgeBaseLoader:
    def __init__(self):
        self.kb_path = settings.KB_PATH
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
    
    def load_and_index_kb(self):
        if not os.path.exists(self.kb_path):
            logger.warning(f"KB path {self.kb_path} does not exist")
            return
        
        loader = DirectoryLoader(
            self.kb_path,
            glob="**/*.md",
            loader_cls=TextLoader,
            show_progress=True
        )
        
        documents = loader.load()
        logger.info(f"Loaded {len(documents)} documents from KB")
        
        if not documents:
            logger.warning("No documents found in KB")
            return
        
        splits = self.text_splitter.split_documents(documents)
        logger.info(f"Split into {len(splits)} chunks")
        
        texts = [doc.page_content for doc in splits]
        metadatas = [{"source": doc.metadata.get("source", "unknown"), "type": "kb"} for doc in splits]
        ids = [f"kb_{i}" for i in range(len(splits))]
        
        vector_store.add_documents(texts, metadatas, ids)
        logger.info("KB indexed successfully")


kb_loader = KnowledgeBaseLoader()
