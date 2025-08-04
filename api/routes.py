from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import List
import os
import tempfile
from api.schemas import (
    QueryRequest, QueryResponse, 
    AddTrainingDocumentsRequest, AddIncidentExcelRequest,
    DocumentResponse, StatsResponse
)
from agents.rag_agent import RAGAgent

router = APIRouter()
rag_agent = RAGAgent()

@router.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process a user query and return the RAG response"""
    try:
        result = rag_agent.process_query(
            query=request.query,
            use_llm_classification=request.use_llm_classification
        )
        return QueryResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/add-training-documents", response_model=DocumentResponse)
async def add_training_documents(request: AddTrainingDocumentsRequest):
    """Add training documents to the user training vector store"""
    try:
        result = rag_agent.add_training_documents(
            documents=request.documents,
            metadatas=request.metadatas
        )
        return DocumentResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/add-incident-excel", response_model=DocumentResponse)
async def add_incident_excel(request: AddIncidentExcelRequest):
    """Add incident data from Excel file to the incident vector store"""
    try:
        if not os.path.exists(request.excel_file_path):
            raise HTTPException(status_code=404, detail="Excel file not found")
        
        result = rag_agent.add_incident_excel(request.excel_file_path)
        return DocumentResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload-incident-excel", response_model=DocumentResponse)
async def upload_incident_excel(file: UploadFile = File(...)):
    """Upload and process an Excel file with incident data"""
    try:
        if not file.filename.endswith(('.xlsx', '.xls')):
            raise HTTPException(status_code=400, detail="File must be an Excel file (.xlsx or .xls)")
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # Process the Excel file
            result = rag_agent.add_incident_excel(tmp_file_path)
            return DocumentResponse(**result)
        finally:
            # Clean up temporary file
            os.unlink(tmp_file_path)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Get statistics about the vector stores"""
    try:
        result = rag_agent.get_stats()
        return StatsResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "RAG API is running"}
