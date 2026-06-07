import os
import streamlit as st
from langchain_ollama import OllamaLLM, OllamaEmbeddings
from langchain_chroma import Chroma

# ── Config ──────────────────────────────────────────────
VECTORSTORE_DIR = "./vectorstore"
EMBED_MODEL     = "nomic-embed-text"
LLM_MODEL       = "qwen2.5:3b"
TOP_K           = 4
# ────────────────────────────────────────────────────────

PROMPT_TEMPLATE = """You are a helpful assistant for an Information Security course.
Use ONLY the context below to answer the question.
If the answer is not in the context, say "I don't have enough information in my notes to answer this."

Context:
{context}

Question: {question}

Answer:"""

# ── Load models once (cached) ────────────────────────────
@st.cache_resource
def load_vectorstore():
    embedder = OllamaEmbeddings(model=EMBED_MODEL)
    return Chroma(
        persist_directory=VECTORSTORE_DIR,
        embedding_function=embedder,
        collection_name="info_security"
    )

@st.cache_resource
def load_llm():
    return OllamaLLM(model=LLM_MODEL)

# ── RAG logic ────────────────────────────────────────────
def ask(vectorstore, llm, question):
    chunks = vectorstore.as_retriever(search_kwargs={"k": TOP_K}).invoke(question)
    context = "\n\n---\n\n".join([c.page_content for c in chunks])
    prompt = PROMPT_TEMPLATE.format(context=context, question=question)
    answer = llm.invoke(prompt)

    sources = []
    seen = set()
    for c in chunks:
        src = os.path.basename(c.metadata.get("source", "unknown"))
        page = c.metadata.get("page", 0) + 1
        key = (src, page)
        if key not in seen:
            seen.add(key)
            sources.append(f"{src} — page {page}")

    return answer, sources

# ── UI ───────────────────────────────────────────────────
st.set_page_config(page_title="IS Assistant", page_icon="📚", layout="centered")

st.title("📚 Information Security Assistant")
st.caption("Ask questions based on your lecture notes (C07–C13)")

# Load resources
vectorstore = load_vectorstore()
llm = load_llm()

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and "sources" in msg:
            with st.expander("📄 Sources"):
                for s in msg["sources"]:
                    st.write(f"• {s}")

# Chat input
if question := st.chat_input("Ask a question about your lectures..."):

    # Show user message
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    # Generate answer
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            answer, sources = ask(vectorstore, llm, question)
        st.markdown(answer)
        with st.expander("📄 Sources"):
            for s in sources:
                st.write(f"• {s}")

    # Save assistant message
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "sources": sources
    })
