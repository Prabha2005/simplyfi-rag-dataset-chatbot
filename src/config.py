"""Central configuration for the RAG chatbot."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# --- Dataset -------------------------------------------------------------
DATA_PATH = Path(os.getenv("DATASET_PATH", BASE_DIR / "data" / "college_faq.csv"))
ID_COL = "id"
QUESTION_COL = "question"
ANSWER_COL = "answer"
CATEGORY_COL = "category"

# --- Embeddings / vector store -------------------------------------------
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
STORAGE_DIR = BASE_DIR / "storage"  # cached FAISS index + documents

# --- Retrieval -----------------------------------------------------------
TOP_K = 3
# Cosine similarity (0-1). Records scoring below this are never sent to the LLM.
SIMILARITY_THRESHOLD = 0.35

# --- LLM (Groq) ----------------------------------------------------------
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# --- Grounding -----------------------------------------------------------
FALLBACK_MESSAGE = "I could not find this information in the provided dataset."
