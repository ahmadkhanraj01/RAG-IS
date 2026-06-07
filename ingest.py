import os
from langchain_community.document_loaders import PyPDFLoader   # keep as-is
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma                             # updated
# ── Config ──────────────────────────────────────────────
PDFS_DIR      = "./pdfs"
VECTORSTORE_DIR = "./vectorstore"
EMBED_MODEL   = "nomic-embed-text"
CHUNK_SIZE    = 500
CHUNK_OVERLAP = 50
# ────────────────────────────────────────────────────────

def load_pdfs(pdfs_dir):
    docs = []
    pdf_files = sorted([f for f in os.listdir(pdfs_dir) if f.endswith(".pdf")])
    print(f"Found {len(pdf_files)} PDFs: {pdf_files}\n")

    for pdf_file in pdf_files:
        path = os.path.join(pdfs_dir, pdf_file)
        print(f"  Loading {pdf_file}...")
        loader = PyPDFLoader(path)
        pages = loader.load()
        print(f"    → {len(pages)} pages")
        docs.extend(pages)

    print(f"\n✅ Total pages loaded: {len(docs)}")
    return docs

def split_documents(docs):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ".", " "]
    )
    chunks = splitter.split_documents(docs)
    print(f"✅ Total chunks created: {len(chunks)}")
    print(f"   (chunk_size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})")
    return chunks

def embed_and_store(chunks):
    print(f"\nEmbedding chunks with '{EMBED_MODEL}'...")
    print("   (this may take a few minutes the first time)\n")

    embedder = OllamaEmbeddings(model=EMBED_MODEL)

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embedder,
        persist_directory=VECTORSTORE_DIR,
        collection_name="info_security"
    )

    print(f"\n✅ Vectorstore saved to: {VECTORSTORE_DIR}/")
    print(f"   Total vectors stored: {vectorstore._collection.count()}")
    return vectorstore

def main():
    print("=" * 50)
    print("  RAG Ingestion Pipeline — Information Security")
    print("=" * 50 + "\n")

    # Step 1: Load
    print("── Step 1: Loading PDFs ──")
    docs = load_pdfs(PDFS_DIR)

    # Step 2: Split
    print("\n── Step 2: Splitting into chunks ──")
    chunks = split_documents(docs)

    # Peek at a sample chunk
    print(f"\n   Sample chunk preview:")
    print(f"   Source: {chunks[0].metadata}")
    print(f"   Text:   {chunks[0].page_content[:200]}...")

    # Step 3: Embed + Store
    print("\n── Step 3: Embedding & storing in ChromaDB ──")
    embed_and_store(chunks)

    print("\n" + "=" * 50)
    print("  Phase 2 Complete! Vectorstore is ready.")
    print("=" * 50)

if __name__ == "__main__":
    main()
