from typing import Literal, List
from config import USER_TRAINING_KEYWORDS, INCIDENT_KEYWORDS
from models.llm import LLMManager

class QueryClassifier:
    def __init__(self):
        self.llm_manager = LLMManager()
        self.llm = self.llm_manager.get_llm()
    
    def classify_query_by_keywords(self, query: str) -> Literal["user_training", "incident", "both"]:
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
    
    def classify_query_with_llm(self, query: str) -> Literal["user_training", "incident", "both"]:
        """Use LLM to classify the query with more context"""
        prompt = f"""
        Analyze the following user query and classify it into one of these categories:
        
        1. "user_training" - if the query is about learning, tutorials, guides, procedures, documentation, or how-to information
        2. "incident" - if the query is about problems, issues, errors, bugs, failures, outages, or troubleshooting
        3. "both" - if the query could relate to both categories or if it's unclear
        
        User Query: "{query}"
        
        Respond with only one word: user_training, incident, or both
        """
        
        try:
            response = self.llm.invoke(prompt).strip().lower()
            
            if "user_training" in response:
                return "user_training"
            elif "incident" in response:
                return "incident"
            else:
                return "both"
        except Exception as e:
            print(f"Error in LLM classification: {e}")
            # Fallback to keyword-based classification
            return self.classify_query_by_keywords(query)
    
    def classify_query(self, query: str, use_llm: bool = True) -> Literal["user_training", "incident", "both"]:
        """Main classification method"""
        if use_llm:
            return self.classify_query_with_llm(query)
        else:
            return self.classify_query_by_keywords(query)
