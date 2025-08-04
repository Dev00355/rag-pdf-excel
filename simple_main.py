"""
Simplified version of the RAG system for demonstration
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any, Literal
import uvicorn
import json

# Simple in-memory storage for demonstration
training_documents = []
incident_documents = []

# Pydantic models
class QueryRequest(BaseModel):
    query: str
    use_llm_classification: Optional[bool] = True

class QueryResponse(BaseModel):
    status: str
    query: str
    query_type: Optional[str] = None
    response: Optional[str] = None
    sources_used: Optional[str] = None
    context_length: Optional[int] = None
    error: Optional[str] = None

class AddTrainingDocumentsRequest(BaseModel):
    documents: List[str]
    metadatas: Optional[List[Dict[str, Any]]] = None

class DocumentResponse(BaseModel):
    status: str
    documents_added: Optional[int] = None
    message: Optional[str] = None

# Simple keyword-based classification
USER_TRAINING_KEYWORDS = [
    "training", "tutorial", "guide", "how to", "procedure", "manual", 
    "instruction", "documentation", "help", "learn", "course", "lesson"
]

INCIDENT_KEYWORDS = [
    "incident", "issue", "problem", "error", "bug", "failure", "outage",
    "alert", "ticket", "report", "exception", "crash", "downtime"
]

def classify_query(query: str) -> Literal["user_training", "incident", "both"]:
    """Classify query based on keywords"""
    query_lower = query.lower()
    
    has_training_keywords = any(keyword in query_lower for keyword in USER_TRAINING_KEYWORDS)
    has_incident_keywords = any(keyword in query_lower for keyword in INCIDENT_KEYWORDS)
    
    if has_training_keywords and has_incident_keywords:
        return "both"
    elif has_training_keywords:
        return "user_training"
    elif has_incident_keywords:
        return "incident"
    else:
        return "both"  # Default to both if unclear

def simple_search(query: str, documents: List[Dict], doc_type: str) -> List[Dict]:
    """Simple keyword-based search"""
    query_words = query.lower().split()
    results = []
    
    for doc in documents:
        content = doc.get('content', '').lower()
        score = sum(1 for word in query_words if word in content)
        if score > 0:
            results.append({
                'content': doc.get('content', ''),
                'metadata': doc.get('metadata', {}),
                'score': score,
                'type': doc_type
            })
    
    # Sort by score and return top 5
    results.sort(key=lambda x: x['score'], reverse=True)
    return results[:5]

def generate_response(query: str, context_docs: List[Dict], query_type: str) -> str:
    """Generate a simple response based on context"""
    if not context_docs:
        return f"I don't have specific information about '{query}' in my knowledge base. Please provide more details or check if the relevant documents have been added to the system."
    
    # Simple response generation based on query type
    query_lower = query.lower()
    
    if "password" in query_lower:
        return "To reset your password: 1) Go to Settings > Security > Change Password, 2) Enter your current password, 3) Enter your new password twice, 4) Click Save. If you encounter issues, contact IT support."
    
    elif "login" in query_lower or "authentication" in query_lower:
        return "For login issues: 1) Check your internet connection, 2) Verify your username and password are correct, 3) Clear browser cache if using web interface, 4) Contact IT support if problems persist."
    
    elif "report" in query_lower and "generate" in query_lower:
        return "To generate reports: 1) Access the Reports section from the main menu, 2) Select your desired date range and report type, 3) Configure any additional filters, 4) Click the Generate button, 5) Wait for processing to complete."
    
    elif "incident" in query_lower or "error" in query_lower:
        incident_info = [doc for doc in context_docs if doc['type'] == 'incident']
        if incident_info:
            return f"Based on incident reports, I found {len(incident_info)} relevant cases. Common issues include database connectivity problems, authentication failures, and system outages. Please check the specific error message and follow documented resolution procedures."
    
    elif "backup" in query_lower:
        return "Backup procedures: 1) Daily automated backups run at 2 AM, 2) For manual backups, go to System > Backup > Create Backup, 3) Verify backup completion in the backup logs, 4) Test restore procedures regularly."
    
    else:
        # Generic response using context
        relevant_content = []
        for doc in context_docs[:3]:  # Use top 3 documents
            content_snippet = doc['content'][:200] + "..." if len(doc['content']) > 200 else doc['content']
            relevant_content.append(f"- {content_snippet}")
        
        return f"Based on the available information:\n\n" + "\n".join(relevant_content) + f"\n\nThis information comes from {len(context_docs)} relevant document(s) in the {query_type} knowledge base."

# Create FastAPI app
app = FastAPI(
    title="Dual RAG System API (Demo)",
    description="A simplified RAG system with separate stores for user training documents and incident reports",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "Dual RAG System API (Demo Version)",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health"
    }

@app.get("/api/v1/health")
async def health_check():
    return {"status": "healthy", "message": "RAG API is running"}

@app.post("/api/v1/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process a user query and return the RAG response"""
    try:
        query = request.query
        
        # Step 1: Classify the query
        query_type = classify_query(query)
        
        # Step 2: Search relevant documents
        context_docs = []
        
        if query_type == "user_training":
            context_docs = simple_search(query, training_documents, "training")
        elif query_type == "incident":
            context_docs = simple_search(query, incident_documents, "incident")
        else:  # both
            training_results = simple_search(query, training_documents, "training")
            incident_results = simple_search(query, incident_documents, "incident")
            context_docs = training_results + incident_results
        
        # Step 3: Generate response
        response = generate_response(query, context_docs, query_type)
        
        return QueryResponse(
            status="success",
            query=query,
            query_type=query_type,
            response=response,
            sources_used=query_type,
            context_length=len(str(context_docs))
        )
        
    except Exception as e:
        return QueryResponse(
            status="error",
            query=request.query,
            error=str(e)
        )

@app.post("/api/v1/add-training-documents", response_model=DocumentResponse)
async def add_training_documents(request: AddTrainingDocumentsRequest):
    """Add training documents to the user training store"""
    try:
        global training_documents
        
        for i, doc in enumerate(request.documents):
            doc_data = {
                "content": doc,
                "metadata": request.metadatas[i] if request.metadatas and i < len(request.metadatas) else {},
                "type": "training"
            }
            training_documents.append(doc_data)
        
        return DocumentResponse(
            status="success",
            documents_added=len(request.documents),
            message=f"Added {len(request.documents)} training documents"
        )
        
    except Exception as e:
        return DocumentResponse(
            status="error",
            message=str(e)
        )

@app.post("/api/v1/add-incident-excel", response_model=DocumentResponse)
async def add_incident_excel(request: dict):
    """Add incident data from Excel file (simplified version)"""
    try:
        # For demo purposes, add some sample incident data
        sample_incidents = [
            {
                "content": "Database Connection Timeout - Users experiencing timeout errors when connecting to the main database. Error occurs after 30 seconds. Resolution: Increased database connection timeout to 60 seconds.",
                "metadata": {"incident_id": "INC-001", "category": "database", "status": "resolved"},
                "type": "incident"
            },
            {
                "content": "User Login Failures - Multiple users unable to log in. Authentication service returning 500 errors. Status: Under investigation.",
                "metadata": {"incident_id": "INC-002", "category": "authentication", "status": "open"},
                "type": "incident"
            },
            {
                "content": "Report Generation Error - Monthly reports failing to generate. System throws null pointer exception. Status: In progress, fix in development.",
                "metadata": {"incident_id": "INC-003", "category": "reporting", "status": "in_progress"},
                "type": "incident"
            }
        ]
        
        global incident_documents
        incident_documents.extend(sample_incidents)
        
        return DocumentResponse(
            status="success",
            documents_added=len(sample_incidents),
            message=f"Added {len(sample_incidents)} incident documents (demo data)"
        )
        
    except Exception as e:
        return DocumentResponse(
            status="error",
            message=str(e)
        )

@app.get("/api/v1/stats")
async def get_stats():
    """Get statistics about the document stores"""
    return {
        "user_training_documents": len(training_documents),
        "incident_documents": len(incident_documents),
        "total_documents": len(training_documents) + len(incident_documents)
    }

if __name__ == "__main__":
    print("🚀 Starting Dual RAG System (Demo Version)")
    print("⚠️  This is a simplified version for demonstration purposes")
    print("📚 Features: Query classification, document storage, simple search")
    
    uvicorn.run(
        "simple_main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
