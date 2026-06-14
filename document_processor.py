import chromadb
from sentence_transformers import SentenceTransformer
import re

model = SentenceTransformer('all-MiniLM-L6-v2')
client = chromadb.PersistentClient(path="./chroma_db")

def clean_text(text):
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'&#\d+;', ' ', text)
    text = re.sub(r'&[a-zA-Z]+;', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text

def chunk_text(text, chunk_size=1000, overlap=200):
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start = end - overlap
        if end == len(text):
            break
    return chunks

def process_document(company_name, text):
    collection_name = re.sub(r'[^a-z0-9-]', '_', company_name.lower())[:50].strip('_')
    try:
        client.delete_collection(collection_name)
    except:
        pass
    collection = client.create_collection(collection_name)
    cleaned = clean_text(text)
    chunks = chunk_text(cleaned)
    print(f"Total chunks: {len(chunks)}")
    batch_size = 100
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i+batch_size]
        embeddings = model.encode(batch).tolist()
        ids = [f"chunk_{j}" for j in range(i, i+len(batch))]
        collection.add(
            embeddings=embeddings,
            documents=batch,
            ids=ids
        )
    print(f"Stored {len(chunks)} chunks in ChromaDB")
    return collection_name

def retrieve_relevant_chunks(collection_name, query, top_k=5):
    collection = client.get_collection(collection_name)
    query_embedding = model.encode([query]).tolist()
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=top_k
    )
    return results["documents"][0]
