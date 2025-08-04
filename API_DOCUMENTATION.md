# Dual RAG System - API Documentation

## 🌐 Base URL
```
http://localhost:8000/api/v1
```

## 📋 Authentication
Currently running in demo mode without authentication. For production, implement JWT tokens:

```bash
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     -X POST http://localhost:8000/api/v1/query
```

## 🔍 Endpoints Overview

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/health` | Health check | No |
| `GET` | `/stats` | System statistics | No |
| `POST` | `/query` | Process user queries | No* |
| `POST` | `/add-training-documents` | Add training documents | Yes* |
| `POST` | `/add-incident-excel` | Add incident data from file path | Yes* |
| `POST` | `/upload-incident-excel` | Upload Excel file | Yes* |

*Auth required in production

## 📖 Detailed API Reference

### 1. Health Check

**GET** `/api/v1/health`

Check if the API is running and healthy.

**Response:**
```json
{
  "status": "healthy",
  "message": "RAG API is running"
}
```

**Example:**
```bash
curl http://localhost:8000/api/v1/health
```

---

### 2. System Statistics

**GET** `/api/v1/stats`

Get statistics about the vector stores and system status.

**Response:**
```json
{
  "user_training_documents": 5,
  "incident_documents": 8,
  "total_documents": 13
}
```

**Example:**
```bash
curl http://localhost:8000/api/v1/stats
```

---

### 3. Process Query

**POST** `/api/v1/query`

Process a user query and return a RAG-generated response.

**Request Body:**
```json
{
  "query": "How do I reset my password?",
  "use_llm_classification": true
}
```

**Parameters:**
- `query` (string, required): The user's question
- `use_llm_classification` (boolean, optional): Use LLM for classification (default: true)

**Response:**
```json
{
  "status": "success",
  "query": "How do I reset my password?",
  "query_type": "user_training",
  "response": "To reset your password: 1) Go to Settings > Security > Change Password...",
  "sources_used": "user_training",
  "context_length": 245
}
```

**Response Fields:**
- `status`: "success" or "error"
- `query`: Original query
- `query_type`: "user_training", "incident", or "both"
- `response`: Generated answer
- `sources_used`: Which knowledge base(s) were used
- `context_length`: Length of context used
- `error`: Error message (if status is "error")

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/query \
     -H "Content-Type: application/json" \
     -d '{
       "query": "What database issues have been reported?",
       "use_llm_classification": true
     }'
```

**Query Classification Logic:**
- **user_training**: Queries about procedures, tutorials, documentation
- **incident**: Queries about problems, errors, troubleshooting
- **both**: Queries that could benefit from both knowledge bases

---

### 4. Add Training Documents

**POST** `/api/v1/add-training-documents`

Add training documents to the user training vector store.

**Request Body:**
```json
{
  "documents": [
    "To reset your password, go to Settings > Security > Change Password",
    "User account creation: Go to Admin Panel > Users > Create New User"
  ],
  "metadatas": [
    {
      "title": "Password Reset Guide",
      "category": "security",
      "type": "procedure"
    },
    {
      "title": "User Creation Manual",
      "category": "admin",
      "type": "procedure"
    }
  ]
}
```

**Parameters:**
- `documents` (array of strings, required): List of document contents
- `metadatas` (array of objects, optional): Metadata for each document

**Response:**
```json
{
  "status": "success",
  "documents_added": 2,
  "message": "Added 2 training documents"
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/add-training-documents \
     -H "Content-Type: application/json" \
     -d '{
       "documents": ["How to generate reports: Access Reports > Generate"],
       "metadatas": [{"category": "reporting", "type": "guide"}]
     }'
```

---

### 5. Add Incident Data from File Path

**POST** `/api/v1/add-incident-excel`

Add incident data from an Excel file using a file path.

**Request Body:**
```json
{
  "excel_file_path": "/path/to/incidents.xlsx"
}
```

**Parameters:**
- `excel_file_path` (string, required): Absolute path to Excel file

**Response:**
```json
{
  "status": "success",
  "documents_added": 15,
  "message": "Added 15 incident documents from Excel file"
}
```

**Excel File Format:**
The Excel file should contain columns like:
- `Incident_ID`: Unique identifier
- `Title`: Brief description
- `Description`: Detailed description
- `Status`: Current status
- `Priority`: Priority level
- `Category`: Incident category
- `Resolution`: Resolution details

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/add-incident-excel \
     -H "Content-Type: application/json" \
     -d '{
       "excel_file_path": "/Users/dev/Desktop/incidents.xlsx"
     }'
```

---

### 6. Upload Excel File

**POST** `/api/v1/upload-incident-excel`

Upload and process an Excel file with incident data.

**Request:**
- Content-Type: `multipart/form-data`
- File field: `file`

**Response:**
```json
{
  "status": "success",
  "documents_added": 10,
  "message": "Added 10 incident documents from uploaded file"
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/upload-incident-excel \
     -F "file=@incidents.xlsx"
```

---

## 🚨 Error Responses

All endpoints return consistent error responses:

```json
{
  "status": "error",
  "error": "Description of the error",
  "query": "original query (if applicable)"
}
```

**Common HTTP Status Codes:**
- `200`: Success
- `400`: Bad Request (invalid input)
- `404`: Not Found (file not found)
- `422`: Validation Error
- `500`: Internal Server Error

---

## 📊 Query Examples by Category

### Training Queries
```json
{
  "query": "How do I create a new user account?",
  "expected_type": "user_training"
}
```

```json
{
  "query": "What are the backup procedures?",
  "expected_type": "user_training"
}
```

### Incident Queries
```json
{
  "query": "What database errors have been reported?",
  "expected_type": "incident"
}
```

```json
{
  "query": "Show me authentication failures",
  "expected_type": "incident"
}
```

### Mixed Queries
```json
{
  "query": "How to troubleshoot login issues?",
  "expected_type": "both"
}
```

---

## 🔧 Integration Examples

### Python Integration
```python
import requests

class RAGClient:
    def __init__(self, base_url="http://localhost:8000/api/v1"):
        self.base_url = base_url
    
    def query(self, question):
        response = requests.post(f"{self.base_url}/query", json={
            "query": question,
            "use_llm_classification": True
        })
        return response.json()
    
    def add_training_docs(self, documents, metadatas=None):
        response = requests.post(f"{self.base_url}/add-training-documents", json={
            "documents": documents,
            "metadatas": metadatas
        })
        return response.json()

# Usage
client = RAGClient()
result = client.query("How do I reset my password?")
print(result["response"])
```

### JavaScript Integration
```javascript
class RAGClient {
    constructor(baseUrl = 'http://localhost:8000/api/v1') {
        this.baseUrl = baseUrl;
    }
    
    async query(question) {
        const response = await fetch(`${this.baseUrl}/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                query: question,
                use_llm_classification: true
            })
        });
        return await response.json();
    }
    
    async uploadExcel(file) {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await fetch(`${this.baseUrl}/upload-incident-excel`, {
            method: 'POST',
            body: formData
        });
        return await response.json();
    }
}

// Usage
const client = new RAGClient();
client.query("What incidents have been reported?")
    .then(result => console.log(result.response));
```

### cURL Examples
```bash
# Health check
curl http://localhost:8000/api/v1/health

# Query processing
curl -X POST http://localhost:8000/api/v1/query \
     -H "Content-Type: application/json" \
     -d '{"query": "How to backup data?", "use_llm_classification": true}'

# Add training documents
curl -X POST http://localhost:8000/api/v1/add-training-documents \
     -H "Content-Type: application/json" \
     -d '{
       "documents": ["Step 1: Login to system", "Step 2: Navigate to settings"],
       "metadatas": [{"type": "tutorial"}, {"type": "tutorial"}]
     }'

# Upload Excel file
curl -X POST http://localhost:8000/api/v1/upload-incident-excel \
     -F "file=@incidents.xlsx"

# Get statistics
curl http://localhost:8000/api/v1/stats
```

---

## 🎯 Best Practices

### 1. Query Optimization
- Use specific, clear questions
- Include context when necessary
- Avoid overly broad queries

### 2. Document Management
- Include relevant metadata
- Use consistent formatting
- Regular updates to keep information current

### 3. Error Handling
- Always check the `status` field
- Implement retry logic for transient errors
- Log errors for debugging

### 4. Performance
- Batch document additions when possible
- Cache frequent queries if needed
- Monitor response times

---

## 📈 Rate Limits (Production)

| Endpoint | Rate Limit | Burst |
|----------|------------|-------|
| `/query` | 10/minute | 20 |
| `/add-training-documents` | 5/minute | 10 |
| `/upload-incident-excel` | 2/minute | 5 |
| `/health` | 60/minute | 100 |

---

## 🔒 Security Notes

- Use HTTPS in production
- Implement proper authentication
- Validate all inputs
- Sanitize uploaded files
- Monitor for abuse

---

## 📞 Support

For issues or questions:
- Check server logs for errors
- Verify Ollama service is running
- Ensure ChromaDB has proper permissions
- Test with simple queries first

The API is designed to be intuitive and follows REST conventions for easy integration with any chatbot or application.
