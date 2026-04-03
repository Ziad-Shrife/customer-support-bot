"""
Configuration file for RAG Customer Support Bot
Adjust these settings to customize system behavior
"""

# ============================================================================
# RETRIEVAL SETTINGS
# ============================================================================

# Similarity threshold for filtering search results (0.0 - 1.0)
# Higher values = stricter matching, fewer but more relevant results
# Lower values = more lenient, more results but potentially less relevant
SIMILARITY_THRESHOLD = 0.3

# Number of top results to retrieve from vector store
TOP_K_RESULTS = 5

# ============================================================================
# CHUNKING SETTINGS
# ============================================================================

# Maximum size of each chunk in characters
# Larger chunks = more context per chunk, fewer total chunks
# Smaller chunks = more granular retrieval, more total chunks
MAX_CHUNK_SIZE = 600

# Minimum chunk size to avoid very small fragments
MIN_CHUNK_SIZE = 20

# ============================================================================
# EMBEDDING MODEL SETTINGS
# ============================================================================

# Embedding model to use
# Options:
# - "all-MiniLM-L6-v2" (fast, good quality, 384 dimensions)
# - "all-mpnet-base-v2" (slower, better quality, 768 dimensions)
# - "paraphrase-multilingual-MiniLM-L12-v2" (multilingual support)
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# ============================================================================
# LLM SETTINGS
# ============================================================================

# Gemini model to use
# Options: "gemini-2.5-flash", "gemini-2.0-flash-exp", "gemini-1.5-pro"
GEMINI_MODEL = "gemini-2.5-flash"

# ============================================================================
# PARSING SETTINGS
# ============================================================================

# Minimum paragraph length to consider (characters)
MIN_PARAGRAPH_LENGTH = 20

# Maximum heading length (characters)
MAX_HEADING_LENGTH = 100

# ============================================================================
# STORAGE SETTINGS
# ============================================================================

# ChromaDB storage path
CHROMA_PATH = "data/chroma"

# Collection name in ChromaDB
COLLECTION_NAME = "support_bot_docs"

# Upload directory for documents
UPLOAD_DIR = "data/uploads"

# ============================================================================
# API SETTINGS
# ============================================================================

# Backend API host and port
API_HOST = "127.0.0.1"
API_PORT = 8000

# CORS settings (for production, restrict to specific origins)
CORS_ORIGINS = ["*"]

# ============================================================================
# UI SETTINGS
# ============================================================================

# Default high precision mode
DEFAULT_HIGH_PRECISION = True

# Default debug mode
DEFAULT_DEBUG_MODE = False

# Maximum file size for upload (bytes)
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB

# ============================================================================
# ADVANCED SETTINGS
# ============================================================================

# Enable/disable specific file types
SUPPORTED_FILE_TYPES = {
    "pdf": True,
    "docx": True,
    "txt": True,
    "xlsx": True,
}

# Batch size for embedding generation
EMBEDDING_BATCH_SIZE = 32

# Cache embeddings (for development)
CACHE_EMBEDDINGS = False
