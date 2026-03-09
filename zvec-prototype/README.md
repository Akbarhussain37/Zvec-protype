# Zvec Local Python Prototype (FAISS)

A standalone, completely local, in-process vector search engine prototype using FAISS and `sentence-transformers` models. 

## Features
- purely Python-based
- **No external Cloud APIs** (Offline-capable embeddings)
- Sub-100ms vector semantic search speeds
- Clean REST API powered by FastAPI

## Setup Instructions

1. **Activate the Virtual Environment:**
   ```bash
   # Windows
   .\venv\Scripts\activate
   ```

2. **Run Data Ingestion/Indexing:**
   Extracts 50 sample QA lines from the Employee Policy CSV and embeds them into `zvec_data`.
   ```bash
   python prep_data.py
   python index.py
   ```

3. **Start the API Server:**
   ```bash
   uvicorn main:app --port 8000
   ```

## API Usage

Endpoint: `POST http://localhost:8000/search`

Request Body (`application/json`):
```json
{
    "query": "Is Aisha Raza compliant with the policies?",
    "top_k": 3
}
```

Example cURL:
```bash
curl -X POST http://localhost:8000/search \
     -H "Content-Type: application/json" \
     -d "{\"query\": \"How are target sales generally measured?\", \"top_k\": 3}"
```
