import faiss
import pickle
import os
import numpy as np
from sentence_transformers import SentenceTransformer

DB_DIR = "./zvec_data"
INDEX_FILE = os.path.join(DB_DIR, "index.faiss")
META_FILE = os.path.join(DB_DIR, "metadata.pkl")

class ZvecSearchEngine:
    def __init__(self):
        print("Initializing Local In-Process Vector DB (FAISS)...")
        if not os.path.exists(INDEX_FILE) or not os.path.exists(META_FILE):
            raise FileNotFoundError("Vector index not found. Did you run index.py?")
            
        self.index = faiss.read_index(INDEX_FILE)
        with open(META_FILE, "rb") as f:
            self.metadata = pickle.load(f)
            
        self.model = SentenceTransformer("all-MiniLM-L6-v2")

    def search(self, query: str, top_k: int = 3):
        # 1. Embed query locally 
        query_embedding = self.model.encode([query], convert_to_numpy=True)
        
        # 2. Search FAISS index locally
        distances, indices = self.index.search(query_embedding, top_k)
        
        results = {
            "ids": [],
            "documents": [],
            "metadatas": [],
            "distances": []
        }
        
        for i, idx in enumerate(indices[0]):
            if idx == -1: 
                continue # FAISS returns -1 if less than top_k items exist
            
            metaItem = self.metadata[idx]
            results["ids"].append(metaItem["id"])
            results["documents"].append(metaItem["document"])
            results["metadatas"].append(metaItem["metadata"])
            results["distances"].append(float(distances[0][i]))
            
        return results
