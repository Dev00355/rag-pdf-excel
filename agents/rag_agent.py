from typing import Dict, Any, List
from langchain.schema import Document
from vector_store.chroma_manager import ChromaManager
from agents.query_classifier import QueryClassifier
from models.llm import LLMManager

class RAGAgent:
    def __init__(self):
        self.chroma_manager = ChromaManager()
        self.query_classifier = QueryClassifier()
        self.llm_manager = LLMManager()
        self.llm = self.llm_manager.get_llm()
    
    def _format_documents(self, documents: List[Document]) -> str:
        """Format documents for context"""
        if not documents:
            return "No relevant documents found."
        
        formatted_docs = []
        for i, doc in enumerate(documents, 1):
            source_type = doc.metadata.get('source_type', 'unknown')
            formatted_docs.append(f"Document {i} ({source_type}):\n{doc.page_content}\n")
        
        return "\n".join(formatted_docs)
    
    def _create_prompt(self, query: str, context: str, query_type: str) -> str:
        """Create a prompt for the LLM"""
        prompt = f"""
        You are a helpful AI assistant that answers questions based on the provided context.
        
        Query Type: {query_type}
        User Question: {query}
        
        Context Information:
        {context}
        
        Instructions:
        - Answer the question based on the provided context
        - If the context doesn't contain enough information, say so clearly
        - Be specific and helpful in your response
        - If the query relates to both training and incidents, provide comprehensive information from both sources
        
        Answer:
        """
        return prompt
    
    def process_query(self, query: str, use_llm_classification: bool = True) -> Dict[str, Any]:
        """Process a user query and return the response"""
        try:
            # Step 1: Classify the query
            query_type = self.query_classifier.classify_query(query, use_llm_classification)
            
            # Step 2: Retrieve relevant documents based on classification
            if query_type == "user_training":
                documents = self.chroma_manager.search_user_training(query, k=5)
                context = self._format_documents(documents)
            elif query_type == "incident":
                documents = self.chroma_manager.search_incidents(query, k=5)
                context = self._format_documents(documents)
            else:  # both
                search_results = self.chroma_manager.search_both(query, k=3)
                all_documents = search_results["user_training"] + search_results["incidents"]
                context = self._format_documents(all_documents)
            
            # Step 3: Generate response using LLM
            prompt = self._create_prompt(query, context, query_type)
            response = self.llm.invoke(prompt)
            
            return {
                "status": "success",
                "query": query,
                "query_type": query_type,
                "response": response.strip(),
                "sources_used": query_type,
                "context_length": len(context)
            }
        
        except Exception as e:
            return {
                "status": "error",
                "query": query,
                "error": str(e)
            }
    
    def add_training_documents(self, documents: List[str], metadatas: List[dict] = None) -> Dict[str, Any]:
        """Add training documents to the vector store"""
        return self.chroma_manager.add_user_training_documents(documents, metadatas)
    
    def add_incident_excel(self, excel_file_path: str) -> Dict[str, Any]:
        """Add incident data from Excel file"""
        return self.chroma_manager.add_incident_documents_from_excel(excel_file_path)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector stores"""
        return self.chroma_manager.get_collection_stats()
