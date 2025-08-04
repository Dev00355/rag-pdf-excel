"""
Test script for the Dual RAG System API
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000/api/v1"

def test_health():
    """Test if the API is running"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print("✅ Health Check:", response.json())
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def add_sample_training_documents():
    """Add sample training documents"""
    training_docs = [
        "To reset your password, navigate to Settings > Security > Change Password. Enter your current password and then your new password twice. Click Save to confirm changes.",
        "User account creation: Go to Admin Panel > Users > Create New User. Fill in the required fields: username, email, and initial password. Set appropriate permissions and click Create.",
        "How to generate reports: Access the Reports section from the main menu. Select your desired date range and report type, then click Generate. Reports will be available in the Downloads section.",
        "Troubleshooting login issues: First, check your internet connection. Then verify your username and password. Clear browser cache if using web interface. If issues persist, contact IT support.",
        "Data backup procedures: Daily backups are automated at 2 AM. Manual backups can be initiated from System > Backup > Create Backup. Always verify backup completion in logs."
    ]
    
    metadatas = [
        {"title": "Password Reset Guide", "category": "security", "type": "procedure"},
        {"title": "User Creation Manual", "category": "admin", "type": "procedure"},
        {"title": "Report Generation Guide", "category": "reporting", "type": "tutorial"},
        {"title": "Login Troubleshooting", "category": "support", "type": "troubleshooting"},
        {"title": "Backup Procedures", "category": "system", "type": "procedure"}
    ]
    
    response = requests.post(f"{BASE_URL}/add-training-documents", json={
        "documents": training_docs,
        "metadatas": metadatas
    })
    
    print("📚 Training Documents Added:", response.json())

def add_incident_data():
    """Add sample incident data"""
    response = requests.post(f"{BASE_URL}/add-incident-excel", json={
        "demo": "true"
    })
    
    print("📊 Incident Data Added:", response.json())

def test_queries():
    """Test various types of queries"""
    test_queries = [
        # Training-related queries
        ("How do I reset my password?", "user_training"),
        ("How to create a new user account?", "user_training"),
        ("What are the backup procedures?", "user_training"),
        
        # Incident-related queries
        ("What incidents have we had with database connections?", "incident"),
        ("Tell me about login failures", "incident"),
        ("What database errors have been reported?", "incident"),
        
        # Mixed queries
        ("How do I troubleshoot login problems?", "both"),
        ("What should I do if reports are not generating?", "both"),
        ("Tell me about authentication issues", "both")
    ]
    
    print("\n" + "="*60)
    print("🔍 TESTING QUERIES")
    print("="*60)
    
    for i, (query, expected_type) in enumerate(test_queries, 1):
        print(f"\n--- Query {i}: {query} ---")
        print(f"Expected Type: {expected_type}")
        
        response = requests.post(f"{BASE_URL}/query", json={
            "query": query,
            "use_llm_classification": True
        })
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Query Type: {result.get('query_type', 'unknown')}")
            print(f"📝 Sources Used: {result.get('sources_used', 'unknown')}")
            print(f"💬 Response: {result.get('response', 'No response')[:200]}...")
            
            # Check if classification matches expectation
            actual_type = result.get('query_type', 'unknown')
            if expected_type == "both" or actual_type == expected_type:
                print("✅ Classification: Correct")
            else:
                print(f"⚠️  Classification: Expected {expected_type}, got {actual_type}")
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")
        
        time.sleep(0.5)  # Small delay between requests

def get_stats():
    """Get system statistics"""
    response = requests.get(f"{BASE_URL}/stats")
    print("\n📈 System Statistics:", json.dumps(response.json(), indent=2))

def main():
    """Main test function"""
    print("🚀 Testing Dual RAG System API")
    print("="*50)
    
    # Test health
    if not test_health():
        print("❌ API is not running. Please start the server first.")
        return
    
    # Add sample data
    print("\n📚 Adding sample training documents...")
    add_sample_training_documents()
    
    print("\n📊 Adding sample incident data...")
    add_incident_data()
    
    # Get stats
    get_stats()
    
    # Test queries
    test_queries()
    
    print("\n" + "="*60)
    print("✅ API TESTING COMPLETED!")
    print("="*60)
    print("\n🌐 You can also test the API interactively:")
    print("- Visit http://localhost:8000/docs for Swagger UI")
    print("- Visit http://localhost:8000 for basic info")
    print("- Use curl or Postman to test endpoints")
    
    print("\n📋 Available Endpoints:")
    print("- POST /api/v1/query - Process user queries")
    print("- POST /api/v1/add-training-documents - Add training docs")
    print("- POST /api/v1/add-incident-excel - Add incident data")
    print("- GET /api/v1/stats - Get system statistics")
    print("- GET /api/v1/health - Health check")

if __name__ == "__main__":
    main()
