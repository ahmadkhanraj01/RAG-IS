from langchain_ollama import OllamaLLM, OllamaEmbeddings

# Test LLM
print("Testing LLM...")
llm = OllamaLLM(model="qwen2.5:3b")
response = llm.invoke("In one sentence, what is information security?")
print(f"LLM Response: {response}\n")

# Test Embeddings
print("Testing Embeddings...")
embedder = OllamaEmbeddings(model="nomic-embed-text")
vector = embedder.embed_query("what is encryption?")
print(f"Embedding vector length: {len(vector)}")
print(f"First 5 values: {vector[:5]}")
print("\n✅ Phase 1 complete! Everything is working.")
