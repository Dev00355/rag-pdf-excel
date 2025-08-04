# Dual RAG System with ChromaDB and Ollama

A comprehensive RAG (Retrieval-Augmented Generation) system that maintains separate vector stores for user training documents and incident reports, using ChromaDB for vector storage and Ollama for embeddings and language models.

## Features

- **Dual Vector Stores**: Separate ChromaDB collections for user training documents and incident reports
- **Intelligent Query Classification**: Automatically determines whether queries should be routed to training docs, incident reports, or both
- **Excel Integration**: Direct processing of incident data from Excel files
- **FastAPI Interface**: RESTful API for easy integration with chatbots
- **Ollama Integration**: Uses local Ollama models for embeddings and text generation

## Architecture

```
├── api/                    # FastAPI routes and schemas
├── agents/                 # RAG agent and query classifier
├── models/                 # LLM and embedding model managers
├── vector_store/           # ChromaDB management
├── config.py              # Configuration settings
├── main.py                # FastAPI application entry point
└── requirements.txt       # Python dependencies
```

## Prerequisites

1. **Install Ollama**: Download and install from [ollama.ai](https://ollama.ai)
2. **Pull Required Models**:
   ```bash
   ollama pull nomic-embed-text
   ollama pull llama3.1
   ```

## Installation

1. **Clone and setup**:
   ```bash
   cd /Users/dev/Desktop/Langgraph-RAG
   pip install -r requirements.txt
   ```

2. **Start the API**:
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000`

## API Endpoints

### Query Processing
- **POST** `/api/v1/query` - Process user queries
- **GET** `/api/v1/health` - Health check
- **GET** `/api/v1/stats` - Get vector store statistics

### Document Management
- **POST** `/api/v1/add-training-documents` - Add training documents
- **POST** `/api/v1/add-incident-excel` - Add incident data from Excel file path
- **POST** `/api/v1/upload-incident-excel` - Upload and process Excel file

## Usage Examples

### 1. Query Processing
```python
import requests

# Send a query
response = requests.post("http://localhost:8000/api/v1/query", json={
    "query": "How do I reset my password?",
    "use_llm_classification": True
})

print(response.json())
```

### 2. Add Training Documents
```python
response = requests.post("http://localhost:8000/api/v1/add-training-documents", json={
    "documents": [
        "To reset your password, go to Settings > Security > Change Password",
        "User training manual: Chapter 1 covers basic navigation"
    ],
    "metadatas": [
        {"title": "Password Reset Guide", "category": "security"},
        {"title": "User Manual Ch1", "category": "navigation"}
    ]
})
```

### 3. Add Incident Data from Excel
```python
response = requests.post("http://localhost:8000/api/v1/add-incident-excel", json={
    "excel_file_path": "/path/to/incidents.xlsx"
})
```

### 4. Upload Excel File
```python
with open("incidents.xlsx", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/v1/upload-incident-excel",
        files={"file": f}
    )
```

## Query Classification

The system automatically classifies queries into three categories:

1. **user_training**: Queries about learning, tutorials, guides, procedures
2. **incident**: Queries about problems, issues, errors, troubleshooting
3. **both**: Queries that could relate to both categories

### Keywords for Classification
- **Training**: training, tutorial, guide, how to, procedure, manual, instruction
- **Incident**: incident, issue, problem, error, bug, failure, outage, alert

## Configuration

Edit `config.py` to customize:

- **Ollama Models**: Change `EMBEDDING_MODEL` and `CHAT_MODEL`
- **ChromaDB Settings**: Modify `CHROMA_PERSIST_DIRECTORY` and collection names
- **Chunk Settings**: Adjust `CHUNK_SIZE` and `CHUNK_OVERLAP`
- **Classification Keywords**: Add/remove keywords for query classification

## Integration with Chatbots

The API is designed to be called from chatbot applications:

```python
# Example chatbot integration
def get_rag_response(user_query):
    response = requests.post("http://localhost:8000/api/v1/query", json={
        "query": user_query,
        "use_llm_classification": True
    })
    
    if response.status_code == 200:
        data = response.json()
        return data["response"]
    else:
        return "Sorry, I couldn't process your request."
```

## Data Persistence

- ChromaDB data is persisted in the `./chroma_db` directory
- Vector stores maintain separate collections for training and incident data
- All document metadata is preserved for traceability

## Troubleshooting

1. **Ollama Connection Issues**: Ensure Ollama is running on `http://localhost:11434`
2. **Model Not Found**: Pull required models using `ollama pull <model-name>`
3. **Excel Processing Errors**: Ensure Excel files have proper formatting and readable data
4. **Memory Issues**: Adjust chunk sizes in `config.py` for large documents

## API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation powered by Swagger UI.
