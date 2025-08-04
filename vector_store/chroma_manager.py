import chromadb
from chromadb.config import Settings
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from typing import List, Optional
import pandas as pd
import os
from config import (
    CHROMA_PERSIST_DIRECTORY, 
    USER_TRAINING_COLLECTION, 
    INCIDENT_COLLECTION,
    CHUNK_SIZE,
    CHUNK_OVERLAP
)
from models.embeddings import EmbeddingManager

class ChromaManager:
    def __init__(self):
        self.embedding_manager = EmbeddingManager()
        self.embeddings = self.embedding_manager.get_embeddings()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP
        )
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=CHROMA_PERSIST_DIRECTORY,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Initialize vector stores
        self.user_training_store = None
        self.incident_store = None
        self._initialize_stores()
    
    def _initialize_stores(self):
        """Initialize the vector stores for both collections"""
        try:
            self.user_training_store = Chroma(
                client=self.client,
                collection_name=USER_TRAINING_COLLECTION,
                embedding_function=self.embeddings
            )
            
            self.incident_store = Chroma(
                client=self.client,
                collection_name=INCIDENT_COLLECTION,
                embedding_function=self.embeddings
            )
        except Exception as e:
            print(f"Error initializing stores: {e}")
    
    def add_user_training_documents(self, documents: List[str], metadatas: Optional[List[dict]] = None):
        """Add user training documents to the user training vector store"""
        try:
            # Create Document objects
            docs = [Document(page_content=doc) for doc in documents]
            
            # Split documents into chunks
            split_docs = self.text_splitter.split_documents(docs)
            
            # Add metadata if provided
            if metadatas:
                for i, doc in enumerate(split_docs):
                    if i < len(metadatas):
                        doc.metadata.update(metadatas[i])
                    doc.metadata['source_type'] = 'user_training'
            
            # Add to vector store
            self.user_training_store.add_documents(split_docs)
            return {"status": "success", "documents_added": len(split_docs)}
        
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def add_incident_documents_from_excel(self, excel_file_path: str):
        """Add incident documents from Excel file to the incident vector store"""
        try:
            # Read Excel file
            df = pd.read_excel(excel_file_path)
            
            documents = []
            metadatas = []
            
            for index, row in df.iterrows():
                # Combine all columns into a single document
                doc_content = ""
                metadata = {"source_type": "incident", "row_index": index}
                
                for col in df.columns:
                    if pd.notna(row[col]):
                        doc_content += f"{col}: {row[col]}\n"
                        metadata[col.lower().replace(' ', '_')] = str(row[col])
                
                documents.append(doc_content.strip())
                metadatas.append(metadata)
            
            # Create Document objects
            docs = [Document(page_content=doc, metadata=meta) 
                   for doc, meta in zip(documents, metadatas)]
            
            # Split documents into chunks
            split_docs = self.text_splitter.split_documents(docs)
            
            # Add to vector store
            self.incident_store.add_documents(split_docs)
            return {"status": "success", "documents_added": len(split_docs)}
        
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def search_user_training(self, query: str, k: int = 5):
        """Search in user training vector store"""
        try:
            results = self.user_training_store.similarity_search(query, k=k)
            return results
        except Exception as e:
            print(f"Error searching user training: {e}")
            return []
    
    def search_incidents(self, query: str, k: int = 5):
        """Search in incident vector store"""
        try:
            results = self.incident_store.similarity_search(query, k=k)
            return results
        except Exception as e:
            print(f"Error searching incidents: {e}")
            return []
    
    def search_both(self, query: str, k: int = 3):
        """Search in both vector stores"""
        user_training_results = self.search_user_training(query, k)
        incident_results = self.search_incidents(query, k)
        
        return {
            "user_training": user_training_results,
            "incidents": incident_results
        }
    
    def get_collection_stats(self):
        """Get statistics about both collections"""
        try:
            user_training_count = self.user_training_store._collection.count()
            incident_count = self.incident_store._collection.count()
            
            return {
                "user_training_documents": user_training_count,
                "incident_documents": incident_count
            }
        except Exception as e:
            return {"error": str(e)}
