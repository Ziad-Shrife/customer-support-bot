from pathlib import Path
from typing import Optional

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.rag.gemini_client import ask_gemini
from backend.rag.parsers import extract_structured
from backend.rag.indexer import index_document_structured, search_documents
from backend.rag.store import reset_collection

app = FastAPI(title="Customer Support Bot - Production Ready")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


class QuestionRequest(BaseModel):
    question: str
    high_precision_mode: bool = True
    include_debug: bool = False


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/test-llm")
def test_llm():
    answer = ask_gemini("Reply in one short sentence: Hello, I am your support bot.")
    return {"answer": answer}


@app.post("/ingest")
async def ingest(file: UploadFile = File(...)):
    """
    Ingest a document with structure-aware parsing.
    Supports: PDF, DOCX, TXT, XLSX
    """
    file_path = UPLOAD_DIR / file.filename

    with open(file_path, "wb") as f:
        f.write(await file.read())

    try:
        # Extract with structure preservation
        structured_chunks = extract_structured(str(file_path))
        
        if not structured_chunks:
            return {"message": "No content found in file.", "chunks_indexed": 0}
        
        # Index with rich metadata
        chunks_count = index_document_structured(structured_chunks, file.filename)
        
        return {
            "message": "File indexed successfully with structure preservation.",
            "filename": file.filename,
            "chunks_indexed": chunks_count,
            "file_type": structured_chunks[0].metadata.get("file_type", "unknown")
        }
    
    except Exception as e:
        return {
            "message": f"Error processing file: {str(e)}",
            "chunks_indexed": 0
        }


@app.post("/ask")
def ask_question(payload: QuestionRequest):
    """
    Answer questions with high precision and strict source adherence.
    
    Features:
    - Similarity threshold filtering
    - High precision mode (exact answer extraction)
    - Rich citations with metadata
    - Optional debug information
    """
    question = payload.question.strip()

    if not question:
        return {"answer": "Question is required.", "citations": [], "debug": None}

    # Search with similarity scores
    results = search_documents(question, top_k=5, return_scores=True)

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    scores = results.get("scores", [[]])[0]

    # If no results pass the similarity threshold
    if not documents:
        return {
            "answer": "No source found. I cannot answer this question from the uploaded documents.",
            "citations": [],
            "debug": {"reason": "No documents passed similarity threshold"}
        }

    # Check if this is Excel data (for special handling)
    is_excel_data = any(meta.get("file_type") == "xlsx" for meta in metadatas)
    
    # Build context with rich metadata
    context_parts = []
    for i, (doc, meta) in enumerate(zip(documents, metadatas)):
        source_info = f"[Source: {meta['source']}"
        
        if "row_id" in meta:
            source_info += f" | Row: {meta['row_id']}"
        elif "page" in meta:
            page_info = f"Page {meta['page']}"
            if "page_end" in meta and meta["page_end"] != meta["page"]:
                page_info += f"-{meta['page_end']}"
            source_info += f" | {page_info}"
        
        if "section" in meta and meta["section"]:
            source_info += f" | Section: {meta['section']}"
        
        source_info += f" | Chunk: {meta['chunk_id']}]"
        
        context_parts.append(f"{source_info}\n{doc}")
    
    context = "\n\n---\n\n".join(context_parts)

    # Different prompts for Excel vs regular documents
    if is_excel_data:
        # Excel/Data Analysis prompt
        prompt = f"""You are a data analysis assistant with access to structured data.

INSTRUCTIONS:
1. The context contains rows from a spreadsheet/database
2. Each row is clearly marked with [Row ID]
3. Analyze the data to answer the question accurately
4. You can:
   - Count rows that match criteria
   - Find maximum/minimum values
   - Compare values across rows
   - Identify patterns or specific records
5. When answering:
   - Be precise with numbers
   - Reference specific row IDs when relevant
   - If you need to count or calculate, do it carefully
6. If the data doesn't contain enough information to answer, say:
   "No source found. I cannot answer this question from the uploaded documents."

Data from spreadsheet:
{context}

Question: {question}

Answer (analyze the data above):"""
        
        answer = ask_gemini(prompt, is_data_analysis=True)
    
    elif payload.high_precision_mode:
        # High precision mode for documents
        prompt = f"""You are a high-precision customer support assistant.

CRITICAL INSTRUCTIONS:
1. Answer ONLY using information explicitly stated in the provided context below
2. Use the EXACT wording from the documents whenever possible
3. Prefer direct quotes over paraphrasing
4. If the answer requires combining information from multiple sources, do so carefully
5. If the answer is NOT explicitly found in the context, respond EXACTLY with:
   "No source found. I cannot answer this question from the uploaded documents."
6. Do NOT use any external knowledge or make assumptions
7. Do NOT add information that is not in the context
8. Keep your answer concise and directly address the question

Context from uploaded documents:
{context}

Question: {question}

Answer (use exact wording from context):"""
        
        answer = ask_gemini(prompt)
    
    else:
        # Standard mode
        prompt = f"""You are a customer support assistant.

Answer the question using ONLY the provided context.
If the answer is not in the context, say:
"No source found. I cannot answer this question from the uploaded documents."

Context:
{context}

Question: {question}

Answer:"""
        
        answer = ask_gemini(prompt)

    # Build rich citations
    citations = []
    for meta, score in zip(metadatas, scores):
        citation = {
            "source": meta["source"],
            "chunk_id": meta["chunk_id"],
            "similarity_score": score
        }
        
        if "page" in meta:
            citation["page"] = meta["page"]
            if "page_end" in meta and meta["page_end"] != meta["page"]:
                citation["page_range"] = f"{meta['page']}-{meta['page_end']}"
        
        if "section" in meta and meta["section"]:
            citation["section"] = meta["section"]
        
        if "file_type" in meta:
            citation["file_type"] = meta["file_type"]
        
        citations.append(citation)

    response = {
        "answer": answer,
        "citations": citations
    }

    # Optional debug information
    if payload.include_debug:
        response["debug"] = {
            "num_chunks_retrieved": len(documents),
            "similarity_scores": scores,
            "retrieved_chunks": [
                {
                    "text": doc[:200] + "..." if len(doc) > 200 else doc,
                    "metadata": meta
                }
                for doc, meta in zip(documents, metadatas)
            ]
        }

    return response


@app.post("/reset")
def reset_index():
    """Reset the vector store (delete all indexed documents)"""
    reset_collection()
    return {"message": "Vector store reset successfully."}