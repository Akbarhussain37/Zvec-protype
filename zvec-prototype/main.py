from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import time
from search import ZvecSearchEngine

app = FastAPI(title="Zvec Local Prototype (Chroma Fallback)")

# Initialize the engine at startup
try:
    engine = ZvecSearchEngine()
except Exception as e:
    print(f"Failed to load vector database. Did you run index.py? Error: {e}")
    engine = None

class SearchRequest(BaseModel):
    query: str
    top_k: int = 3

@app.post("/search")
def perform_search(req: SearchRequest):
    if not engine:
        raise HTTPException(status_code=500, detail="Vector search engine is not loaded.")
    
    start_time = time.time()
    
    # Query the local database
    results = engine.search(query=req.query, top_k=req.top_k)
    
    duration_ms = (time.time() - start_time) * 1000

    return {
        "status": "success",
        "duration_ms": round(duration_ms, 2),
        "query": req.query,
        "results": {
            "ids": results.get("ids", []),
            "documents": results.get("documents", []),
            "metadata": results.get("metadatas", []),
            "distances": results.get("distances", [])
        }
    }
