"""
Example of how to integrate the Dual RAG System with a chatbot
This demonstrates how a chatbot application would call the RAG API
"""

import requests
import json
from typing import List, Dict, Any

class ChatbotRAGClient:
    """Client for integrating with the Dual RAG System API"""
    
    def __init__(self, api_base_url: str = "http://localhost:8000/api/v1"):
        self.api_base_url = api_base_url
        self.conversation_history = []
    
    def add_to_history(self, user_message: str, bot_response: str):
        """Add conversation to history (chatbot handles context)"""
        self.conversation_history.append({
            "user": user_message,
            "bot": bot_response,
            "timestamp": "2025-08-04T12:21:43+05:30"
        })
    
    def get_rag_response(self, user_query: str) -> Dict[str, Any]:
        """Get response from RAG system"""
        try:
            response = requests.post(f"{self.api_base_url}/query", json={
                "query": user_query,
                "use_llm_classification": True
            })
            
            if response.status_code == 200:
                return response.json()
            else:
                return {
                    "status": "error",
                    "error": f"API error: {response.status_code}"
                }
        except Exception as e:
            return {
                "status": "error", 
                "error": f"Connection error: {str(e)}"
            }
    
    def chat(self, user_message: str) -> str:
        """Main chat function that integrates RAG with conversation context"""
        
        # Get RAG response
        rag_result = self.get_rag_response(user_message)
        
        if rag_result["status"] == "success":
            bot_response = rag_result["response"]
            
            # Add context information for transparency
            query_type = rag_result.get("query_type", "unknown")
            sources = rag_result.get("sources_used", "unknown")
            
            # Enhance response with context info
            enhanced_response = f"{bot_response}\n\n_Source: {sources} knowledge base_"
            
        else:
            enhanced_response = "I'm sorry, I encountered an issue processing your request. Please try again or contact support."
        
        # Add to conversation history
        self.add_to_history(user_message, enhanced_response)
        
        return enhanced_response
    
    def get_conversation_context(self, last_n: int = 3) -> str:
        """Get recent conversation context"""
        recent_history = self.conversation_history[-last_n:] if self.conversation_history else []
        context = []
        
        for exchange in recent_history:
            context.append(f"User: {exchange['user']}")
            context.append(f"Bot: {exchange['bot']}")
        
        return "\n".join(context)

def simulate_chatbot_conversation():
    """Simulate a chatbot conversation using the RAG system"""
    
    print("🤖 Chatbot with Dual RAG System")
    print("=" * 50)
    print("This demonstrates how a chatbot would integrate with the RAG API")
    print("The chatbot handles conversation context, while RAG provides knowledge")
    print()
    
    # Initialize chatbot client
    chatbot = ChatbotRAGClient()
    
    # Simulate conversation
    test_conversations = [
        "Hi, I need help resetting my password",
        "What should I do if I can't log in?",
        "Have there been any recent database issues?",
        "How do I generate monthly reports?",
        "What incidents have been reported about authentication?",
        "Can you help me with backup procedures?"
    ]
    
    for i, user_message in enumerate(test_conversations, 1):
        print(f"👤 User: {user_message}")
        
        bot_response = chatbot.chat(user_message)
        print(f"🤖 Bot: {bot_response}")
        print("-" * 50)
    
    print("\n📊 Conversation Summary:")
    print(f"Total exchanges: {len(chatbot.conversation_history)}")
    print("\nConversation History:")
    for i, exchange in enumerate(chatbot.conversation_history, 1):
        print(f"{i}. User: {exchange['user'][:50]}...")
        print(f"   Bot: {exchange['bot'][:50]}...")

def test_api_endpoints():
    """Test individual API endpoints"""
    
    print("\n🔧 Testing Individual API Endpoints")
    print("=" * 50)
    
    base_url = "http://localhost:8000/api/v1"
    
    # Test health endpoint
    print("1. Health Check:")
    response = requests.get(f"{base_url}/health")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
    
    # Test stats endpoint
    print("\n2. Statistics:")
    response = requests.get(f"{base_url}/stats")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
    
    # Test query endpoint with different types
    test_queries = [
        ("How to reset password?", "training-focused"),
        ("Database connection errors", "incident-focused"),
        ("Login troubleshooting guide", "mixed query")
    ]
    
    print("\n3. Query Processing:")
    for query, description in test_queries:
        print(f"\n   Query ({description}): {query}")
        response = requests.post(f"{base_url}/query", json={
            "query": query,
            "use_llm_classification": True
        })
        
        if response.status_code == 200:
            result = response.json()
            print(f"   Classification: {result.get('query_type', 'unknown')}")
            print(f"   Response: {result.get('response', 'No response')[:100]}...")
        else:
            print(f"   Error: {response.status_code}")

def demonstrate_excel_integration():
    """Demonstrate how Excel files would be processed"""
    
    print("\n📊 Excel Integration Demo")
    print("=" * 50)
    
    # In a real implementation, you would:
    # 1. Upload Excel file via /api/v1/upload-incident-excel endpoint
    # 2. Or specify file path via /api/v1/add-incident-excel endpoint
    
    print("For Excel integration, you would:")
    print("1. Prepare Excel file with incident data")
    print("2. Use POST /api/v1/upload-incident-excel to upload file")
    print("3. Or use POST /api/v1/add-incident-excel with file path")
    print("4. System automatically processes and indexes the data")
    
    # Simulate adding incident data
    base_url = "http://localhost:8000/api/v1"
    response = requests.post(f"{base_url}/add-incident-excel", json={"demo": "true"})
    
    print(f"\nDemo incident data addition:")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

if __name__ == "__main__":
    print("🚀 Dual RAG System - Chatbot Integration Demo")
    print("=" * 60)
    
    # Run the demonstrations
    simulate_chatbot_conversation()
    test_api_endpoints()
    demonstrate_excel_integration()
    
    print("\n" + "=" * 60)
    print("✅ INTEGRATION DEMO COMPLETED")
    print("=" * 60)
    
    print("\n💡 Key Integration Points:")
    print("- Chatbot handles conversation context and history")
    print("- RAG system provides knowledge-based responses")
    print("- Query classification routes to appropriate knowledge base")
    print("- Responses include source information for transparency")
    print("- Easy to extend with additional document types")
    
    print("\n🔗 Next Steps:")
    print("- Install Ollama for production-grade embeddings and LLM")
    print("- Replace mock models with real Ollama models")
    print("- Add authentication and rate limiting")
    print("- Implement proper error handling and logging")
    print("- Scale with proper vector database setup")
