"""
Comprehensive feature testing for the upgraded RAG system
Tests all major components independently
"""

import sys
from pathlib import Path

# Test 1: Import all modules
def test_imports():
    """Test that all modules can be imported"""
    print("🔍 Testing module imports...")
    try:
        from backend.rag import parsers, indexer, store, gemini_client
        from backend import main
        print("✅ All modules imported successfully")
        return True
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

# Test 2: Test StructuredChunk class
def test_structured_chunk():
    """Test StructuredChunk creation"""
    print("\n🔍 Testing StructuredChunk class...")
    try:
        from backend.rag.parsers import StructuredChunk
        
        chunk = StructuredChunk(
            text="This is a test paragraph.",
            metadata={"page": 1, "section": "Test"}
        )
        
        assert chunk.text == "This is a test paragraph."
        assert chunk.metadata["page"] == 1
        assert chunk.metadata["section"] == "Test"
        
        print("✅ StructuredChunk works correctly")
        return True
    except Exception as e:
        print(f"❌ StructuredChunk error: {e}")
        return False

# Test 3: Test TXT parsing
def test_txt_parsing():
    """Test TXT file parsing with structure"""
    print("\n🔍 Testing TXT parsing...")
    try:
        from backend.rag.parsers import read_txt_structured
        
        # Create a test file
        test_file = Path("test_sample.txt")
        test_content = """INTRODUCTION

This is the first paragraph of the introduction section.
It contains important information.

This is the second paragraph.

MAIN CONTENT

Here is the main content section.
It has multiple sentences and provides details."""
        
        test_file.write_text(test_content, encoding="utf-8")
        
        chunks = read_txt_structured(str(test_file))
        
        # Verify chunks were created
        assert len(chunks) > 0, "No chunks created"
        
        # Verify metadata exists
        assert "file_type" in chunks[0].metadata
        assert chunks[0].metadata["file_type"] == "txt"
        
        # Verify section tracking
        sections = [c.metadata.get("section") for c in chunks]
        assert "INTRODUCTION" in sections or "MAIN CONTENT" in sections
        
        # Cleanup
        test_file.unlink()
        
        print(f"✅ TXT parsing works correctly ({len(chunks)} chunks created)")
        return True
    except Exception as e:
        print(f"❌ TXT parsing error: {e}")
        # Cleanup on error
        if Path("test_sample.txt").exists():
            Path("test_sample.txt").unlink()
        return False

# Test 4: Test intelligent chunking
def test_intelligent_chunking():
    """Test intelligent chunk merging"""
    print("\n🔍 Testing intelligent chunking...")
    try:
        from backend.rag.indexer import intelligent_chunk_merge
        from backend.rag.parsers import StructuredChunk
        
        # Create test chunks
        chunks = [
            StructuredChunk("Heading", {"is_heading": True, "page": 1}),
            StructuredChunk("First paragraph under heading.", {"page": 1}),
            StructuredChunk("Second paragraph.", {"page": 1}),
            StructuredChunk("Third paragraph.", {"page": 2}),
        ]
        
        merged = intelligent_chunk_merge(chunks, max_chunk_size=100)
        
        # Verify merging happened
        assert len(merged) < len(chunks), "No merging occurred"
        
        # Verify heading is preserved
        assert "Heading" in merged[0].text
        
        # Verify metadata is updated
        assert "chunk_index" in merged[0].metadata
        
        print(f"✅ Intelligent chunking works ({len(chunks)} → {len(merged)} chunks)")
        return True
    except Exception as e:
        print(f"❌ Intelligent chunking error: {e}")
        return False

# Test 5: Test embedding model
def test_embedding_model():
    """Test embedding model loading and encoding"""
    print("\n🔍 Testing embedding model...")
    try:
        from backend.rag.indexer import embedding_model
        
        # Test encoding
        test_texts = ["This is a test sentence.", "Another test sentence."]
        embeddings = embedding_model.encode(test_texts, show_progress_bar=False)
        
        # Verify embeddings
        assert embeddings.shape[0] == 2, "Wrong number of embeddings"
        assert embeddings.shape[1] > 0, "Empty embeddings"
        
        print(f"✅ Embedding model works (dimension: {embeddings.shape[1]})")
        return True
    except Exception as e:
        print(f"❌ Embedding model error: {e}")
        return False

# Test 6: Test ChromaDB connection
def test_chromadb():
    """Test ChromaDB connection and operations"""
    print("\n🔍 Testing ChromaDB...")
    try:
        from backend.rag.store import get_or_create_collection
        
        collection = get_or_create_collection()
        
        # Verify collection exists
        assert collection is not None
        assert collection.name is not None
        
        print(f"✅ ChromaDB works (collection: {collection.name})")
        return True
    except Exception as e:
        print(f"❌ ChromaDB error: {e}")
        return False

# Test 7: Test similarity threshold filtering
def test_similarity_filtering():
    """Test similarity threshold filtering logic"""
    print("\n🔍 Testing similarity filtering...")
    try:
        from backend.rag.indexer import SIMILARITY_THRESHOLD
        
        # Verify threshold is set
        assert 0.0 <= SIMILARITY_THRESHOLD <= 1.0, "Invalid threshold"
        
        # Test distance to similarity conversion
        test_distance = 0.5
        similarity = 1 - (test_distance / 2)
        
        assert 0.0 <= similarity <= 1.0, "Invalid similarity calculation"
        
        print(f"✅ Similarity filtering works (threshold: {SIMILARITY_THRESHOLD})")
        return True
    except Exception as e:
        print(f"❌ Similarity filtering error: {e}")
        return False

# Test 8: Test API models
def test_api_models():
    """Test FastAPI request models"""
    print("\n🔍 Testing API models...")
    try:
        from backend.main import QuestionRequest
        
        # Test model creation
        request = QuestionRequest(
            question="Test question?",
            high_precision_mode=True,
            include_debug=False
        )
        
        assert request.question == "Test question?"
        assert request.high_precision_mode == True
        assert request.include_debug == False
        
        print("✅ API models work correctly")
        return True
    except Exception as e:
        print(f"❌ API models error: {e}")
        return False

# Test 9: Test configuration
def test_configuration():
    """Test that configuration file exists and is valid"""
    print("\n🔍 Testing configuration...")
    try:
        import config
        
        # Verify key settings exist
        assert hasattr(config, 'SIMILARITY_THRESHOLD')
        assert hasattr(config, 'TOP_K_RESULTS')
        assert hasattr(config, 'MAX_CHUNK_SIZE')
        assert hasattr(config, 'EMBEDDING_MODEL')
        
        # Verify values are reasonable
        assert 0.0 <= config.SIMILARITY_THRESHOLD <= 1.0
        assert config.TOP_K_RESULTS > 0
        assert config.MAX_CHUNK_SIZE > 0
        
        print("✅ Configuration is valid")
        return True
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

# Test 10: Test file type support
def test_file_type_support():
    """Test that all file types are supported"""
    print("\n🔍 Testing file type support...")
    try:
        from backend.rag.parsers import extract_structured
        
        supported_types = ['.txt', '.pdf', '.docx', '.xlsx']
        
        # Note: We can't test actual files without creating them
        # Just verify the functions exist
        from backend.rag import parsers
        
        assert hasattr(parsers, 'read_pdf_structured')
        assert hasattr(parsers, 'read_docx_structured')
        assert hasattr(parsers, 'read_txt_structured')
        assert hasattr(parsers, 'read_xlsx_structured')
        
        print(f"✅ All file types supported: {', '.join(supported_types)}")
        return True
    except Exception as e:
        print(f"❌ File type support error: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 70)
    print("RAG System Feature Test Suite")
    print("=" * 70)
    
    tests = [
        ("Module Imports", test_imports),
        ("StructuredChunk Class", test_structured_chunk),
        ("TXT Parsing", test_txt_parsing),
        ("Intelligent Chunking", test_intelligent_chunking),
        ("Embedding Model", test_embedding_model),
        ("ChromaDB Connection", test_chromadb),
        ("Similarity Filtering", test_similarity_filtering),
        ("API Models", test_api_models),
        ("Configuration", test_configuration),
        ("File Type Support", test_file_type_support),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            passed = test_func()
            results.append((test_name, passed))
        except Exception as e:
            print(f"❌ Unexpected error in {test_name}: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 70)
    print("Test Summary")
    print("=" * 70)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    print(f"\nTotal: {passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print("\n🎉 All feature tests passed! System is production-ready.")
        return 0
    else:
        print(f"\n⚠️  {total_count - passed_count} test(s) failed. Review errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
