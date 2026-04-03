"""
Test script for the upgraded RAG system
Run this after starting the backend server
"""

import requests
import json
from pathlib import Path

API_BASE = "http://127.0.0.1:8000"

def test_health():
    """Test if backend is running"""
    print("🔍 Testing backend health...")
    try:
        response = requests.get(f"{API_BASE}/health", timeout=5)
        if response.ok:
            print("✅ Backend is running!")
            return True
        else:
            print("❌ Backend returned error")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to backend: {e}")
        print("   Make sure to start the backend with: uvicorn backend.main:app --reload")
        return False

def test_llm():
    """Test LLM connection"""
    print("\n🔍 Testing LLM connection...")
    try:
        response = requests.get(f"{API_BASE}/test-llm", timeout=10)
        if response.ok:
            data = response.json()
            print(f"✅ LLM is working! Response: {data['answer']}")
            return True
        else:
            print(f"❌ LLM test failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ LLM test error: {e}")
        return False

def test_ingest():
    """Test document ingestion"""
    print("\n🔍 Testing document ingestion...")
    
    # Check if test files exist
    test_files = list(Path("data/uploads").glob("*.*"))
    
    if not test_files:
        print("⚠️  No test files found in data/uploads/")
        print("   Upload a document through the UI first")
        return False
    
    print(f"   Found {len(test_files)} files in uploads folder")
    return True

def test_search():
    """Test search functionality"""
    print("\n🔍 Testing search and question answering...")
    
    test_question = "What is this document about?"
    
    try:
        response = requests.post(
            f"{API_BASE}/ask",
            json={
                "question": test_question,
                "high_precision_mode": True,
                "include_debug": True
            },
            timeout=30
        )
        
        if response.ok:
            data = response.json()
            print(f"✅ Search is working!")
            print(f"   Answer: {data['answer'][:100]}...")
            print(f"   Citations: {len(data['citations'])} sources")
            
            if data.get('debug'):
                print(f"   Retrieved chunks: {data['debug']['num_chunks_retrieved']}")
                print(f"   Similarity scores: {data['debug']['similarity_scores']}")
            
            return True
        else:
            print(f"❌ Search failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Search error: {e}")
        return False

def main():
    print("=" * 60)
    print("RAG System Test Suite")
    print("=" * 60)
    
    results = []
    
    # Run tests
    results.append(("Backend Health", test_health()))
    
    if results[-1][1]:  # Only continue if backend is up
        results.append(("LLM Connection", test_llm()))
        results.append(("Document Ingestion", test_ingest()))
        results.append(("Search & QA", test_search()))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    print(f"\nTotal: {passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print("\n🎉 All tests passed! System is ready to use.")
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")

if __name__ == "__main__":
    main()
