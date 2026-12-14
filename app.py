"""Streamlit chat interface for the RAG dataset chatbot.  Run: streamlit run app.py"""
import streamlit as st

from src.chatbot import build_chatbot
from src.config import SIMILARITY_THRESHOLD, TOP_K
from src.llm import LLMError

st.set_page_config(page_title="College FAQ Chatbot", page_icon="🎓")


@st.cache_resource(show_spinner="Loading dataset and building the vector index...")
def load_bot():
    return build_chatbot()


def render_sources(sources):
    with st.expander(f"Retrieved records ({len(sources)})"):
        for s in sources:
            tag = "✅ sent to LLM" if s["used_in_prompt"] else "⛔ below threshold"
            st.markdown(f"**Record #{s['source_id']}** · {s['category']} · similarity `{s['score']:.2f}` · {tag}")
            st.caption(f"Q: {s['question']}")
            st.write(s["answer"])


st.title("🎓 College FAQ Chatbot")
st.caption("A RAG chatbot that answers **only** from the supplied dataset. "
           "If the answer isn't there, it says so.")

try:
    bot, stats = load_bot()
except Exception as exc:
    st.error(f"Could not start the chatbot: {exc}")
    st.stop()

with st.sidebar:
    st.header("Settings")
    top_k = st.slider("Top-k records", 1, 8, TOP_K)
    threshold = st.slider("Similarity threshold", 0.0, 1.0, float(SIMILARITY_THRESHOLD), 0.01,
                          help="Records scoring below this are never sent to the LLM.")
    show_sources = st.toggle("Show retrieved sources", value=True)
    if st.button("🧹 Clear chat"):
        st.session_state.messages = []
        st.rerun()
    st.divider()
    st.subheader("Dataset")
    st.write(f"Rows loaded: {stats['rows_loaded']}")
    st.write(f"Missing removed: {stats['missing_removed']}")
    st.write(f"Duplicates removed: {stats['duplicates_removed']}")
    st.write(f"Searchable documents: {stats['documents']}")
    if not bot.llm.is_configured:
        st.warning("GROQ_API_KEY is not set. Add it to .env to enable answers.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources") and show_sources:
            render_sources(msg["sources"])

if question := st.chat_input("Ask a question about the college..."):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching the dataset..."):
                result = bot.ask(question, top_k=top_k, threshold=threshold)
            st.markdown(result.answer)
            if show_sources and result.sources:
                render_sources(result.sources)
            st.session_state.messages.append(
                {"role": "assistant", "content": result.answer, "sources": result.sources})
        except LLMError as exc:
            st.error(str(exc))
        except Exception as exc:
            st.error(f"Something went wrong while retrieving the answer: {exc}")
