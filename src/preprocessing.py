"""Step 2: turn dataset rows into searchable text documents."""
from src.config import ANSWER_COL, CATEGORY_COL, ID_COL, QUESTION_COL


def chunk_text(text: str, max_words: int = 150, overlap: int = 20):
    """Split long text into overlapping word chunks (short FAQ answers stay whole)."""
    words = text.split()
    if len(words) <= max_words:
        return [text]
    chunks, start = [], 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + max_words]))
        if start + max_words >= len(words):
            break
        start += max_words - overlap
    return chunks


def build_documents(df):
    """One document per row (or per chunk of a long answer), keeping a source reference."""
    documents = []
    for row in df.to_dict("records"):
        source_id = int(row[ID_COL])
        for i, chunk in enumerate(chunk_text(row[ANSWER_COL])):
            documents.append({
                "doc_id": f"{source_id}-{i}",
                "source_id": source_id,
                "chunk": i,
                "category": row[CATEGORY_COL],
                "question": row[QUESTION_COL],
                "answer": chunk,
                "text": f"Category: {row[CATEGORY_COL]}. Question: {row[QUESTION_COL]} Answer: {chunk}",
            })
    return documents
