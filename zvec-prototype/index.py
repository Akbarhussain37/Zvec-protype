import json
import os
import faiss
import numpy as np
import pickle
from sentence_transformers import SentenceTransformer

DB_DIR = "./zvec_data"
DATA_FILE = "data.json"
INDEX_FILE = os.path.join(DB_DIR, "index.faiss")
META_FILE = os.path.join(DB_DIR, "metadata.pkl")

def main():
    if not os.path.exists(DATA_FILE):
        print(f"❌ {DATA_FILE} not found. Run prep_data.py first.")
        return

    print("Loading data...")
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    print("Initializing local FAISS DB (Zvec fallback)...")
    os.makedirs(DB_DIR, exist_ok=True)
    
    # Strictly local: No Cloud APIs
    model = SentenceTransformer("all-MiniLM-L6-v2")
    
    documents = []
    metadata = {}
    
    for i, item in enumerate(data):
        combined_text = f"Question: {item['question']}\nAnswer: {item['answer']}"
        documents.append(combined_text)
        metadata[i] = {
            "id": item["id"],
            "document": combined_text,
            "metadata": item["metadata"]
        }

    print(f"Embedding {len(documents)} documents locally. This may take a moment...")
    embeddings = model.encode(documents, convert_to_numpy=True)
    
    # Initialize FAISS Index
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    
    # Add to index
    index.add(embeddings)
    
    # Save to disk
    faiss.write_index(index, INDEX_FILE)
    with open(META_FILE, "wb") as f:
        pickle.dump(metadata, f)

    print(f"✅ Successfully created local FAISS index at {INDEX_FILE}")

if __name__ == "__main__":
    main()
