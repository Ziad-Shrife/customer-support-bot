"""
Final System Test - RAG Customer Support Bot
Tests all components to ensure everything works correctly
"""

import os
import sys
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing imports...")
    try:
        from backend.rag.parsers import extract_structured, StructuredChunk
        from backend.rag.indexer import index_document_structured, search_documents
        from backend.rag.store import get_or_create_collection, reset_collection
        from backend.rag.gemini_client import ask_gemini
        print("✅ All imports successful")
        return True
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def test_parsers():
    """Test file parsers"""
    print("\n🔍 Testing parsers...")
    try:
        from backend.rag.parsers import read_txt_structured, StructuredChunk
        
        # Create a test file
        test_file = Path("test_temp.txt")
        test_file.write_text("Test Heading\n\nThis is a test paragraph with enough text to be processed correctly.")
        
        chunks = read_txt_structured(str(test_file))
        
        # Clean up
        test_file.unlink()
        
        if chunks and len(chunks) > 0:
            print(f"✅ Parser works - extracted {len(chunks)} chunks")
            return True
        else:
            print("❌ Parser returned no chunks")
            return False
    except Exception as e:
        print(f"❌ Parser error: {e}")
        return False

def test_store():
    """Test ChromaDB store"""
    print("\n🔍 Testing ChromaDB store...")
    try:
        from backend.rag.store import get_or_create_collection
        
        collection = get_or_create_collection()
        print(f"✅ ChromaDB connection successful")
        print(f"   Collection name: {collection.name}")
        return True
    except Exception as e:
        print(f"❌ Store error: {e}")
        return False

def test_embeddings():
    """Test embedding model"""
    print("\n🔍 Testing embedding model...")
    try:
        from sentence_transformers import SentenceTransformer
        
        model = SentenceTransformer("all-MiniLM-L6-v2")
        test_text = ["This is a test sentence"]
        embeddings = model.encode(test_text)
        
        print(f"✅ Embedding model works")
        print(f"   Embedding dimension: {len(embeddings[0])}")
        return True
    except Exception as e:
        print(f"❌ Embedding error: {e}")
        return False

def test_groq_api():
    """Test Groq API connection"""
    print("\n🔍 Testing Groq API...")
    
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print("⚠️  GROQ_API_KEY not set - skipping API test")
        print("   Set it with: $env:GROQ_API_KEY='your_key_here'")
        return None
    
    try:
        from groq import Groq
        
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": "Say 'test successful' in 2 words"}],
            temperature=0.0,
            max_tokens=10
        )
        
        answer = response.choices[0].message.content
        print(f"✅ Groq API works")
        print(f"   Response: {answer}")
        return True
    except Exception as e:
        print(f"❌ Groq API error: {e}")
        return False

def test_full_workflow():
    """Test complete RAG workflow"""
    print("\n🔍 Testing full RAG workflow...")
    try:
        from backend.rag.parsers import StructuredChunk
        from backend.rag.indexer import index_document_structured, search_documents
        from backend.rag.store import reset_collection
        
        # Reset collection
        reset_collection()
        
        # Create test chunks
        chunks = [
            StructuredChunk(
                text="Customer support is available 24/7 via email and phone.",
                metadata={"file_type": "txt", "section": "Support"}
            ),
            StructuredChunk(
                text="Our return policy allows returns within 30 days of purchase.",
                metadata={"file_type": "txt", "section": "Returns"}
            )
        ]
        
        # Index
        count = index_document_structured(chunks, "test_doc.txt")
        print(f"   Indexed {count} chunks")
        
        # Search
        results = search_documents("What is the return policy?", top_k=2, return_scores=True)
        
        if results["documents"][0]:
            print(f"✅ Full workflow works")
            print(f"   Found {len(results['documents'][0])} results")
            if results["scores"][0]:
                print(f"   Top similarity: {results['scores'][0][0]:.2%}")
            return True
        else:
            print("❌ Search returned no results")
            return False
    except Exception as e:
        print(f"❌ Workflow error: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("RAG CUSTOMER SUPPORT BOT - FINAL SYSTEM TEST")
    print("=" * 60)
    
    results = {
        "Imports": test_imports(),
        "Parsers": test_parsers(),
        "ChromaDB Store": test_store(),
        "Embeddings": test_embeddings(),
        "Groq API": test_groq_api(),
        "Full Workflow": test_full_workflow()
    }
    
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for test_name, result in results.items():
        if result is True:
            status = "✅ PASS"
        elif result is False:
            status = "❌ FAIL"
        else:
            status = "⚠️  SKIP"
        print(f"{test_name:20s} {status}")
    
    passed = sum(1 for r in results.values() if r is True)
    failed = sum(1 for r in results.values() if r is False)
    skipped = sum(1 for r in results.values() if r is None)
    
    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed, {skipped} skipped")
    print("=" * 60)
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! System is ready to use.")
        return 0
    else:
        print(f"\n⚠️  {failed} test(s) failed. Please fix the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
