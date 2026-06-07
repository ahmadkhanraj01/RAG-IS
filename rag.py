import os
from langchain_ollama import OllamaLLM, OllamaEmbeddings
# NEW
from langchain_chroma import Chroma

# ── Config ──────────────────────────────────────────────
VECTORSTORE_DIR = "./vectorstore"
EMBED_MODEL     = "nomic-embed-text"
LLM_MODEL       = "qwen2.5:3b"
TOP_K           = 4   # how many chunks to retrieve
# ────────────────────────────────────────────────────────

PROMPT_TEMPLATE = """You are a helpful assistant for an Information Security course.
Use ONLY the context below to answer the question.
If the answer is not in the context, say "I don't have enough information in my notes to answer this."

Context:
{context}

Question: {question}

Answer:"""


def load_vectorstore():
    embedder = OllamaEmbeddings(model=EMBED_MODEL)
    vectorstore = Chroma(
        persist_directory=VECTORSTORE_DIR,
        embedding_function=embedder,
        collection_name="info_security"
    )
    print(f"✅ Loaded vectorstore ({vectorstore._collection.count()} vectors)\n")
    return vectorstore


def retrieve(vectorstore, question):
    retriever = vectorstore.as_retriever(search_kwargs={"k": TOP_K})
    chunks = retriever.invoke(question)
    return chunks


def build_prompt(chunks, question):
    context = "\n\n---\n\n".join([c.page_content for c in chunks])
    return PROMPT_TEMPLATE.format(context=context, question=question)


def show_sources(chunks):
    print("\n📚 Sources used:")
    seen = set()
    for c in chunks:
        src = c.metadata.get("source", "unknown")
        page = c.metadata.get("page", "?")
        key = (src, page)
        if key not in seen:
            seen.add(key)
            pdf_name = os.path.basename(src)
            print(f"   • {pdf_name}  —  page {page + 1}")


def ask(vectorstore, llm, question):
    print(f"\n🔍 Retrieving relevant chunks...")
    chunks = retrieve(vectorstore, question)

    prompt = build_prompt(chunks, question)

    print(f"🤖 Generating answer...\n")
    print("─" * 50)
    response = llm.invoke(prompt)
    print(response)
    print("─" * 50)

    show_sources(chunks)


def main():
    print("=" * 50)
    print("  RAG Query Engine — Information Security")
    print("=" * 50 + "\n")

    vectorstore = load_vectorstore()
    llm = OllamaLLM(model=LLM_MODEL)

    print("Type your question below. Type 'quit' to exit.\n")

    while True:
        question = input("\n❓ Your question: ").strip()

        if not question:
            continue
        if question.lower() in ("quit", "exit", "q"):
            print("\nGoodbye! 👋")
            break

        ask(vectorstore, llm, question)


if __name__ == "__main__":
    main()
