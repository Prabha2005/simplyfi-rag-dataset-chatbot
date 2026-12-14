"""Step 7: the RAG pipeline - retrieve, apply the grounding gate, generate."""
from dataclasses import dataclass, field

from src.config import DATA_PATH, EMBEDDING_MODEL, FALLBACK_MESSAGE, STORAGE_DIR
from src.data_loader import clean_dataset, load_dataset
from src.embeddings import Embedder
from src.llm import GroqLLM
from src.preprocessing import build_documents
from src.retriever import Retriever
from src.vector_store import VectorStore


@dataclass
class ChatResult:
    question: str
    answer: str
    answered: bool                      # True only if an answer came from retrieved context
    reason: str = ""
    sources: list = field(default_factory=list)  # all top-k hits, flagged with used_in_prompt


class RAGChatbot:
    def __init__(self, retriever: Retriever, llm):
        self.retriever = retriever
        self.llm = llm

    def ask(self, question: str, top_k=None, threshold=None) -> ChatResult:
        question = (question or "").strip()
        if not question:
            return ChatResult(question, "Please type a question.", False, "empty question")

        all_hits, relevant = self.retriever.retrieve(question, top_k, threshold)

        # Grounding gate 1: nothing relevant enough -> fallback, the LLM is never called.
        if not relevant:
            return ChatResult(question, FALLBACK_MESSAGE, False,
                              "no record passed the similarity threshold", all_hits)

        answer = self.llm.generate(question, relevant)

        # Grounding gate 2: the LLM itself may decline; normalise to the exact fallback text.
        if FALLBACK_MESSAGE.lower().rstrip(".") in answer.lower():
            return ChatResult(question, FALLBACK_MESSAGE, False,
                              "LLM found no answer in the retrieved context", all_hits)

        return ChatResult(question, answer, True, "answered from retrieved context", all_hits)


def build_chatbot(data_path=DATA_PATH, storage_dir=STORAGE_DIR, rebuild=False, embedder=None, llm=None):
    """Load + clean data, build (or reuse) the FAISS index, and return (chatbot, stats)."""
    df, stats = clean_dataset(load_dataset(data_path))
    documents = build_documents(df)
    stats["documents"] = len(documents)

    embedder = embedder or Embedder()
    store = VectorStore()
    model_name = getattr(embedder, "model_name", EMBEDDING_MODEL)
    fingerprint = VectorStore.fingerprint(documents, model_name)

    if rebuild or not store.load(storage_dir, fingerprint):
        vectors = embedder.encode([d["text"] for d in documents])  # embeddings computed once, then cached
        store.build(vectors, documents)
        store.save(storage_dir, fingerprint)

    return RAGChatbot(Retriever(embedder, store), llm or GroqLLM()), stats
