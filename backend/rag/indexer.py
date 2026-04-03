from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
from backend.rag.store import get_or_create_collection
from backend.rag.parsers import StructuredChunk

# Using a strong embedding model
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# Similarity threshold for high-precision retrieval
SIMILARITY_THRESHOLD = 0.15  # Lowered further for PDF content


def intelligent_chunk_merge(chunks: List[StructuredChunk], max_chunk_size: int = 600) -> List[StructuredChunk]:
    """
    Intelligently merge structured chunks while preserving semantic boundaries.
    - Keep headings with their content
    - Group related paragraphs
    - Don't split mid-sentence
    """
    if not chunks:
        return []
    
    merged = []
    current_text = []
    current_metadata = chunks[0].metadata.copy()
    current_size = 0
    
    for i, chunk in enumerate(chunks):
        chunk_len = len(chunk.text)
        
        # If this is a heading, start a new chunk (unless we just started)
        if chunk.metadata.get("is_heading") and current_text and current_size > 100:
            # Save current chunk
            merged.append(StructuredChunk(
                text="\n\n".join(current_text),
                metadata=current_metadata
            ))
            # Start new chunk with heading
            current_text = [chunk.text]
            current_metadata = chunk.metadata.copy()
            current_metadata["chunk_index"] = len(merged)
            current_size = chunk_len
        
        # If adding this would exceed max size, save current and start new
        elif current_size + chunk_len > max_chunk_size and current_text:
            merged.append(StructuredChunk(
                text="\n\n".join(current_text),
                metadata=current_metadata
            ))
            current_text = [chunk.text]
            current_metadata = chunk.metadata.copy()
            current_metadata["chunk_index"] = len(merged)
            current_size = chunk_len
        
        # Otherwise, add to current chunk
        else:
            current_text.append(chunk.text)
            current_size += chunk_len
            
            # Update metadata to reflect range
            if "paragraph_index" in chunk.metadata:
                current_metadata["paragraph_end"] = chunk.metadata["paragraph_index"]
            if "page" in chunk.metadata and "page_end" not in current_metadata:
                current_metadata["page_end"] = chunk.metadata["page"]
            elif "page" in chunk.metadata:
                current_metadata["page_end"] = max(
                    current_metadata.get("page_end", 0),
                    chunk.metadata["page"]
                )
    
    # Don't forget the last chunk
    if current_text:
        merged.append(StructuredChunk(
            text="\n\n".join(current_text),
            metadata=current_metadata
        ))
    
    return merged


def index_document_structured(chunks: List[StructuredChunk], source_name: str) -> int:
    """
    Index structured chunks with rich metadata.
    """
    collection = get_or_create_collection()
    
    # Intelligently merge chunks
    merged_chunks = intelligent_chunk_merge(chunks)
    
    if not merged_chunks:
        return 0
    
    # Prepare data for indexing
    texts = [chunk.text for chunk in merged_chunks]
    embeddings = embedding_model.encode(texts, show_progress_bar=False).tolist()
    
    ids = []
    metadatas = []
    
    for i, chunk in enumerate(merged_chunks):
        chunk_id = f"{source_name}_{i}"
        ids.append(chunk_id)
        
        # Enrich metadata
        metadata = chunk.metadata.copy()
        metadata["source"] = source_name
        metadata["chunk_id"] = i
        metadata["chunk_length"] = len(chunk.text)
        
        metadatas.append(metadata)
    
    # Add to ChromaDB
    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )
    
    return len(merged_chunks)


def search_documents(query: str, top_k: int = 5, return_scores: bool = False) -> Dict[str, Any]:
    """
    High-precision search with similarity threshold.
    Returns only results above the similarity threshold.
    """
    collection = get_or_create_collection()
    
    query_embedding = embedding_model.encode([query], show_progress_bar=False).tolist()[0]
    
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )
    
    # Filter by similarity threshold
    # ChromaDB returns distances (lower is better), convert to similarity
    filtered_docs = []
    filtered_metas = []
    filtered_scores = []
    
    if results["distances"] and results["distances"][0]:
        for doc, meta, distance in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        ):
            # Convert distance to similarity (cosine similarity = 1 - distance/2 for L2)
            similarity = 1 - (distance / 2)
            
            if similarity >= SIMILARITY_THRESHOLD:
                filtered_docs.append(doc)
                filtered_metas.append(meta)
                filtered_scores.append(round(similarity, 3))
    
    result = {
        "documents": [filtered_docs] if filtered_docs else [[]],
        "metadatas": [filtered_metas] if filtered_metas else [[]],
    }
    
    if return_scores:
        result["scores"] = [filtered_scores] if filtered_scores else [[]]
    
    return result


# Legacy function for backward compatibility
def index_document(text: str, source_name: str) -> int:
    """Legacy function - converts text to basic chunks"""
    from backend.rag.parsers import StructuredChunk
    
    # Simple paragraph split
    paragraphs = text.split("\n\n")
    chunks = [
        StructuredChunk(
            text=p.strip(),
            metadata={"paragraph_index": i, "file_type": "legacy"}
        )
        for i, p in enumerate(paragraphs) if p.strip()
    ]
    
    return index_document_structured(chunks, source_name)