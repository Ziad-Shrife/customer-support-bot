# AI Customer Support Bot

A document-grounded question-answering assistant built with Retrieval-Augmented Generation (RAG). Upload support documents, ask questions, and receive answers grounded in retrieved context with source references.

**Stack:** Python · FastAPI · Streamlit · Groq / Llama 3.3 70B · Sentence Transformers · ChromaDB

[Arabic documentation](README_AR.md) · [Demo recording](Recording%202026-03-27%20050434.mp4)

## Features

- Ingest PDF, DOCX, TXT and XLSX documents.
- Embed text and retrieve relevant document chunks from ChromaDB.
- Generate grounded responses using an LLM through the Groq API.
- Display source information and abstain when no suitable context is retrieved.
- Expose a REST API and an interactive Streamlit interface.

## Architecture

```text
Documents → parsing / chunking → embeddings → ChromaDB
                                                ↓
Question → semantic retrieval → context → Groq LLM → answer + sources
                                                ↑
                                     FastAPI / Streamlit
```

## Run locally

### 1. Install dependencies

Clone the repository and run from its root:

```bash
git clone https://github.com/Ziad-Shrife/customer-support-bot.git
cd customer-support-bot
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure the Groq API key

Set the environment variable before starting the backend. Never commit real API keys.

```powershell
$env:GROQ_API_KEY="your_api_key_here"
```

For macOS / Linux:

```bash
export GROQ_API_KEY="your_api_key_here"
```

### 3. Start the backend

```bash
uvicorn backend.main:app --reload --port 8000
```

API documentation: http://localhost:8000/docs

### 4. Start the frontend in another terminal

Activate the same virtual environment, then run:

```bash
streamlit run frontend/app.py
```

Open http://localhost:8501, upload a document, and ask a question about it.

## API overview

| Endpoint | Purpose |
| --- | --- |
| `/health` | Backend health check |
| `/test-llm` | Check LLM connectivity |
| `/ingest` | Upload and index documents |
| `/ask` | Retrieve context and generate answers |
| `/reset` | Reset the local document index |

## Evaluation & next steps

This repository is a local portfolio prototype, not a production service. It does not yet establish a standardized retrieval accuracy or response latency benchmark. Planned improvements:

- Build a labeled document Q&A evaluation set and measure retrieval recall, answer faithfulness and abstention.
- Add repeatable automated tests, latency reporting and CI.
- Improve upload validation, authentication, document isolation and deployment configuration.

## What this project demonstrates

Document ingestion, semantic search, LLM integration, RAG orchestration and Python API/UI development in one end-to-end application.
