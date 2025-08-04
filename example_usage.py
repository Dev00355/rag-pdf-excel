"""
Example usage script for the Dual RAG System
This script demonstrates how to interact with the API
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:8000/api/v1"

def test_health():
    """Test if the API is running"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print("Health Check:", response.json())
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        print("❌ API is not running. Please start the server first.")
        return False

def add_sample_training_documents():
    """Add sample training documents"""
    training_docs = [
        "To reset your password, navigate to Settings > Security > Change Password. Enter your current password and then your new password twice.",
        "User account creation: Go to Admin Panel > Users > Create New User. Fill in the required fields: username, email, and initial password.",
        "How to generate reports: Access the Reports section from the main menu. Select your desired date range and report type, then click Generate.",
        "Troubleshooting login issues: First, check your internet connection. Then verify your username and password. If issues persist, contact IT support.",
        "Data backup procedures: Daily backups are automated at 2 AM. Manual backups can be initiated from System > Backup > Create Backup."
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
    
    print("Training Documents Added:", response.json())

def create_sample_incident_excel():
    """Create a sample Excel file with incident data"""
    import pandas as pd
    
    incident_data = {
        "Incident_ID": ["INC-001", "INC-002", "INC-003", "INC-004", "INC-005"],
        "Title": [
            "Database Connection Timeout",
            "User Login Failures",
            "Report Generation Error",
            "Email Service Outage",
            "File Upload Issues"
        ],
        "Description": [
            "Users experiencing timeout errors when connecting to the main database. Error occurs after 30 seconds.",
            "Multiple users unable to log in. Authentication service returning 500 errors.",
            "Monthly reports failing to generate. System throws null pointer exception.",
            "Email notifications not being sent. SMTP server connection refused.",
            "File uploads failing for files larger than 10MB. Server returns 413 error."
        ],
        "Status": ["Resolved", "Open", "In Progress", "Resolved", "Open"],
        "Priority": ["High", "Critical", "Medium", "High", "Low"],
        "Category": ["Database", "Authentication", "Reporting", "Email", "File System"],
        "Resolution": [
            "Increased database connection timeout to 60 seconds. Updated connection pool settings.",
            "Under investigation. Checking authentication service logs.",
            "Identified bug in report generator. Fix in development.",
            "Restarted SMTP service. Updated firewall rules.",
            "Under investigation. Checking server disk space and upload limits."
        ]
    }
    
    df = pd.DataFrame(incident_data)
    excel_path = "/Users/dev/Desktop/Langgraph-RAG/sample_incidents.xlsx"
    df.to_excel(excel_path, index=False)
    print(f"Sample Excel file created: {excel_path}")
    return excel_path

def add_incident_data():
    """Add incident data from Excel file"""
    excel_path = create_sample_incident_excel()
    
    response = requests.post(f"{BASE_URL}/add-incident-excel", json={
        "excel_file_path": excel_path
    })
    
    print("Incident Data Added:", response.json())

def test_queries():
    """Test various types of queries"""
    test_queries = [
        # Training-related queries
        "How do I reset my password?",
        "How to create a new user account?",
        "What are the backup procedures?",
        
        # Incident-related queries
        "What incidents have we had with database connections?",
        "Tell me about login failures",
        "What email issues have been reported?",
        
        # Mixed queries
        "How do I troubleshoot login problems?",
        "What should I do if reports are not generating?",
        "Tell me about file upload issues and how to fix them"
    ]
    
    print("\n" + "="*50)
    print("TESTING QUERIES")
    print("="*50)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n--- Query {i}: {query} ---")
        
        response = requests.post(f"{BASE_URL}/query", json={
            "query": query,
            "use_llm_classification": True
        })
        
        if response.status_code == 200:
            result = response.json()
            print(f"Query Type: {result.get('query_type', 'unknown')}")
            print(f"Sources Used: {result.get('sources_used', 'unknown')}")
            print(f"Response: {result.get('response', 'No response')}")
        else:
            print(f"Error: {response.status_code} - {response.text}")
        
        time.sleep(1)  # Small delay between requests

def get_stats():
    """Get vector store statistics"""
    response = requests.get(f"{BASE_URL}/stats")
    print("\nVector Store Statistics:", response.json())

def main():
    """Main function to run all examples"""
    print("🚀 Starting Dual RAG System Example Usage")
    
    # Check if API is running
    if not test_health():
        return
    
    print("\n📚 Adding sample training documents...")
    add_sample_training_documents()
    
    print("\n📊 Adding sample incident data...")
    add_incident_data()
    
    print("\n📈 Getting statistics...")
    get_stats()
    
    print("\n🔍 Testing queries...")
    test_queries()
    
    print("\n✅ Example usage completed!")
    print("\nYou can now:")
    print("- Visit http://localhost:8000/docs for API documentation")
    print("- Use the API endpoints in your chatbot application")
    print("- Add more documents using the API endpoints")

if __name__ == "__main__":
    main()
