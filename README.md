# 📚 RAG-IS — Information Security RAG Assistant

> A fully local, privacy-first Retrieval-Augmented Generation (RAG) system built on top of university lecture notes for the Information Security subject. Ask questions in plain English and get accurate, cited answers — all running on your own machine, no internet required.

---

## 🧠 What is RAG?

**RAG (Retrieval-Augmented Generation)** is a technique that combines two powerful ideas:

1. **Retrieval** — Search a knowledge base (your PDFs) for the most relevant pieces of information
2. **Generation** — Feed those pieces to a Large Language Model (LLM) to generate a coherent, accurate answer

Without RAG, an LLM answers from its training data alone — which may be outdated or simply not know your specific lecture content. With RAG, every answer is **grounded in your actual documents**.

```
┌─────────────────────────────────────────────────────────────────┐
│                        HOW IT WORKS                             │
│                                                                 │
│  Your PDFs ──► Split into Chunks ──► Embed ──► ChromaDB        │
│                                                     │           │
│  Your Question ──► Embed ──► Find Similar Chunks ──┘           │
│                                                     │           │
│                             Chunks + Question ──► LLM ──► Answer│
└─────────────────────────────────────────────────────────────────┘
```

---

## ✨ Features

- 🔒 **Fully Local** — No data leaves your machine. No API keys. No internet required.
- 📄 **PDF Ingestion** — Automatically loads and processes all lecture PDFs
- 🔍 **Semantic Search** — Finds relevant content by meaning, not just keywords
- 🤖 **LLM-Powered Answers** — Uses Ollama to run open-source LLMs locally
- 📌 **Source Citations** — Every answer shows which PDF and page it came from
- 💬 **Chat Interface** — Clean Streamlit UI with full conversation history
- ⚡ **Cached Models** — Fast responses after the first question (models stay in memory)

---

## 🖥️ My Hardware

This project was built and tested on:

| Component | Spec |
|-----------|------|
| Laptop | Dell Vostro 7500 |
| CPU | Intel Core i7-10750H |
| RAM | 16 GB |
| GPU | NVIDIA GTX 1650 Ti (4 GB VRAM) |
| OS | Ubuntu Linux |

> The GTX 1650 Ti handles `qwen2.5:3b` smoothly via GPU acceleration through Ollama.

---

## 🗂️ Project Structure

```
RAG-IS/
│
├── pdfs/               ← Lecture PDFs (C07–C13)
│   ├── C07.pdf         (DAC, MAC, RBAC, Authorization)
│   ├── C08.pdf         (Software Vulnerabilities)
│   ├── C09.pdf         (Malware)
│   ├── C10.pdf         (Network Security)
│   ├── C10a.pdf        (Network Security cont.)
│   ├── C11.pdf         (Cryptography)
│   ├── C12.pdf         (Firewalls & IDS)
│   └── C13.pdf         (Security Policies)
│
├── vectorstore/        ← ChromaDB persistent storage (auto-created, not in git)
│
├── ingest.py           ← Phase 2: Load PDFs, chunk, embed, store
├── rag.py              ← Phase 3: CLI query interface
├── app.py              ← Phase 4: Streamlit chat UI
├── test_ollama.py      ← Phase 1: Connection test
│
├── requirements.txt    ← All Python dependencies
├── .gitignore          ← Excludes venv/, vectorstore/, __pycache__/
└── README.md           ← You are here
```

---

## 🛠️ Tech Stack

| Layer | Tool | Purpose |
|-------|------|---------|
| **LLM** | `qwen2.5:3b` via Ollama | Generates natural language answers |
| **Embeddings** | `nomic-embed-text` via Ollama | Converts text to semantic vectors |
| **Vector DB** | ChromaDB | Stores and searches embeddings |
| **PDF Loading** | LangChain + PyPDF | Extracts text from PDF pages |
| **Text Splitting** | LangChain RecursiveCharacterTextSplitter | Breaks text into overlapping chunks |
| **Orchestration** | LangChain | Ties retrieval and generation together |
| **UI** | Streamlit | Browser-based chat interface |
| **Runtime** | Python 3.10+ | Core language |

---

## 🚀 How to Run It

### Prerequisites

Make sure you have the following installed:

- [Python 3.10+](https://www.python.org/)
- [Ollama](https://ollama.com/) installed and running

### Step 1 — Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/RAG-IS.git
cd RAG-IS
```

### Step 2 — Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate        # Linux/macOS
# venv\Scripts\activate         # Windows
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Pull Ollama models

```bash
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

### Step 5 — Add your PDFs

Drop your PDF files into the `pdfs/` folder:

```bash
ls pdfs/
# C07.pdf  C08.pdf  C09.pdf  ...
```

### Step 6 — Ingest the PDFs (run once)

```bash
python ingest.py
```

This will:
- Load all PDFs from `pdfs/`
- Split them into 500-token chunks with 50-token overlap
- Embed each chunk using `nomic-embed-text`
- Save everything to `vectorstore/` (persistent ChromaDB)

> ⚠️ Only run this once. If you re-run it, delete `vectorstore/` first to avoid duplicates:
> ```bash
> rm -rf vectorstore/
> python ingest.py
> ```

### Step 7 — Launch the chat UI

```bash
streamlit run app.py
```

Then open your browser at: **http://localhost:8501**
<img width="1920" height="957" alt="Screenshot from 2026-06-07 09-38-55" src="https://github.com/user-attachments/assets/6309cf4a-358b-4fd0-908b-b8914f336c34" />


---

## 💻 CLI Mode (optional)

If you prefer the terminal over the browser UI:

```bash
python rag.py
```

```
==================================================
  RAG Query Engine — Information Security
==================================================

✅ Loaded vectorstore (392 vectors)

Type your question below. Type 'quit' to exit.

❓ Your question: What is RBAC?

🔍 Retrieving relevant chunks...
🤖 Generating answer...

──────────────────────────────────────────────────
RBAC (Role-Based Access Control) is an access control
model where permissions are assigned to roles rather
than directly to users...
──────────────────────────────────────────────────

📚 Sources used:
   • C07.pdf  —  page 4
```

Type `quit` to exit.

---

## ⚙️ Configuration

All key settings are at the top of each script:

**`ingest.py`**
```python
PDFS_DIR        = "./pdfs"        # where your PDFs live
VECTORSTORE_DIR = "./vectorstore" # where ChromaDB saves
EMBED_MODEL     = "nomic-embed-text"
CHUNK_SIZE      = 500             # tokens per chunk
CHUNK_OVERLAP   = 50              # overlap between chunks
```

**`rag.py` and `app.py`**
```python
VECTORSTORE_DIR = "./vectorstore"
EMBED_MODEL     = "nomic-embed-text"
LLM_MODEL       = "qwen2.5:3b"   # swap for gemma3:4b if preferred
TOP_K           = 4               # number of chunks retrieved per query
```

---

## 📊 Dataset Stats

| Metric | Value |
|--------|-------|
| PDF files | 8 |
| Total pages | 190 |
| Chunks created | 392 |
| Vectors stored | 392 |
| Embedding dimensions | 768 |
| Chunk size | 500 tokens |
| Chunk overlap | 50 tokens |

---

## 💬 Example Questions to Try

```
What are the types of malware?
How does malware spread?
Write a note on the malware lifecycle in detail
What is symmetric vs asymmetric encryption?
What are common software vulnerabilities?
How do firewalls protect a network?
What is a denial of service attack?
Explain the CIA triad
```

---

## 🔒 Privacy

This project runs **100% offline**:

- No data is sent to any external server
- No API keys required
- Your lecture notes never leave your machine
- Ollama runs models entirely on local hardware

---

## 📦 Requirements

Full list of dependencies is in `requirements.txt`. Key packages:

```
langchain==1.3.4
langchain-community==0.4.2
langchain-ollama==1.1.0
langchain-chroma
langchain-text-splitters==1.1.2
chromadb==1.5.9
pypdf==6.13.0
streamlit
ollama==0.6.2
```

Install all at once:
```bash
pip install -r requirements.txt
```

---

## 🗺️ Development Roadmap

This project was built in 4 phases:

| Phase | Goal | Status |
|-------|------|--------|
| **Phase 1** | Environment setup & Ollama connection test | ✅ Done |
| **Phase 2** | PDF ingestion pipeline (load → chunk → embed → store) | ✅ Done |
| **Phase 3** | CLI retrieval + generation query engine | ✅ Done |
| **Phase 4** | Streamlit chat UI with source citations | ✅ Done |

### Possible Future Improvements

- [ ] Add conversation memory (multi-turn follow-up questions)
- [ ] Support uploading new PDFs through the UI
- [ ] Add a confidence score per retrieved chunk
- [ ] Switch to a more powerful LLM (e.g. `gemma4:e2b`) when hardware allows
- [ ] Add re-ranking of retrieved chunks for better accuracy
- [ ] Export answers as PDF/Word notes

---

## 👨‍💻 Author

**Muhammad Ahmad Khan**
- Built as a first RAG project for the Information Security subject
- Hardware: Dell Vostro 7500 | i7-10750H | 16GB RAM | GTX 1650 Ti
- Built with: Python, LangChain, ChromaDB, Ollama, Streamlit

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

> **Note:** The PDF lecture files are university course materials and are not included in this repository.

---

*Built from scratch as a learning project — from zero RAG knowledge to a fully working local AI assistant in one session.* 🚀
