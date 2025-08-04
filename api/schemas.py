from pydantic import BaseModel
from typing import List, Optional, Dict, Any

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

class AddIncidentExcelRequest(BaseModel):
    excel_file_path: str

class DocumentResponse(BaseModel):
    status: str
    documents_added: Optional[int] = None
    message: Optional[str] = None

class StatsResponse(BaseModel):
    user_training_documents: Optional[int] = None
    incident_documents: Optional[int] = None
    error: Optional[str] = None
