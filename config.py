import os
from typing import Dict, Any

# Ollama Configuration
OLLAMA_BASE_URL = "http://localhost:11434"
EMBEDDING_MODEL = "nomic-embed-text"
CHAT_MODEL = "llama3.1"

# ChromaDB Configuration
CHROMA_PERSIST_DIRECTORY = "./chroma_db"
USER_TRAINING_COLLECTION = "user_training_docs"
INCIDENT_COLLECTION = "incident_reports"

# Document Processing Configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Query Classification Keywords
USER_TRAINING_KEYWORDS = [
    "training", "tutorial", "guide", "how to", "procedure", "manual", 
    "instruction", "documentation", "help", "learn", "course", "lesson"
]

INCIDENT_KEYWORDS = [
    "incident", "issue", "problem", "error", "bug", "failure", "outage",
    "alert", "ticket", "report", "exception", "crash", "downtime"
]

# API Configuration
API_HOST = "0.0.0.0"
API_PORT = 8000
