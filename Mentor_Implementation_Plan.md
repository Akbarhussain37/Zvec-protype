# FAQ Chatbot Implementation & Architecture Plan

## 1. Executive Summary
This document outlines the final implementation plan, architecture, and data flow for the offline-capable HR FAQ Chatbot. The system utilizes a **Retrieval-Augmented Generation (RAG)** approach, prioritizing data privacy by keeping the vector database and semantic search strictly local, while utilizing a cloud LLM strictly for natural language synthesis and formatting.

---

## 2. System Architecture Diagram

The application is structured into a 3-tier architecture, establishing a clear separation of concerns between the user interface, the API orchestration layer, and the offline data retrieval engine.

```mermaid
graph TD
    subgraph Frontend Interface
        React[React.js UI]
    end

    subgraph API Gateway & Orchestration
        NodeJS[Node.js / Express Server]
        OpenAI[OpenAI API]
    end

    subgraph Zvec Vector Engine Local Data
        FastAPI[Python FastAPI Server]
        FAISS[(FAISS Vector Database)]
        ST[Sentence Transformers]
        CSV[Employee CSV Dataset]
    end

    CSV -->|"pre_data.py / index.py"| FAISS
    React -- "HTTP POST (/ask)" --> NodeJS
    NodeJS -- "HTTP POST (/search)" --> FastAPI
    FastAPI <--> ST
    FastAPI <--> FAISS
    NodeJS -- "Context + Rules" --> OpenAI
```

### Component Breakdown
1. **Frontend (Port 5173 - React/Vite):** Provides the conversational user interface. It handles state management, displays loading indicators, and correctly renders markdown formatting (bullet points, line breaks) injected by the LLM.
2. **Backend Gateway (Port 3000 - Node.js):** The central orchestrator. It enforces strict topic guardrails, intercepts queries, communicates with the vector engine for context, and orchestrates the final prompt to OpenAI.
3. **Zvec Vector Engine (Port 8000 - Python/FAISS):** The mathematical retrieval engine. It operates 100% locally. It uses `sentence-transformers` (`all-MiniLM-L6-v2`) to embed text and FAISS to calculate multi-dimensional distances between user queries and the local employee dataset.

---

## 3. Data Flow & Execution Sequence

The following sequence diagram illustrates exactly how data moves through the system from the moment a user asks a question to the moment the final answer is rendered on the screen.

```mermaid
sequenceDiagram
    participant User
    participant React as React (Frontend)
    participant Node as Node.js (Backend)
    participant Python as Zvec (Python API)
    participant FAISS as Local FAISS DB
    participant LLM as OpenAI (gpt-4o)

    User->>React: Submit Query e.g., "Performance of Ali?"
    React->>Node: POST /ask { question: "..." }
    
    %% Vector Retrieval Phase
    Note over Node,FAISS: Step 1: Local Knowledge Retrieval
    Node->>Python: POST /search { query: "...", top_k: 5 }
    Python->>Python: Map text to mathematical vector
    Python->>FAISS: Compute Euclidean distances
    FAISS-->>Python: Return closest 5 textual records
    Python-->>Node: Return JSON results
    
    %% Guardrail Phase
    rect rgb(240, 200, 200)
        Note over Node: Step 2: Strict Guardrail Enforcement
        Node->>Node: Filter out records with Distance > 1.95
        alt Unrelated Topic e.g., "Rules of basketball"
            Node-->>React: Return polite decline message
            React-->>User: "I can only answer HR questions..."
        end
    end
    
    %% Synthesis Phase
    Note over Node,LLM: Step 3: LLM Synthesis & Formatting
    Node->>Node: Concatenate valid records into contextText
    Node->>LLM: Send Strict System Prompt + Context + Question
    Note right of LLM: Prompt enforces bullet-point <br/>formatting and blocks external data
    LLM-->>Node: Return summarized bulleted markdown
    Node-->>React: Return JSON { answer: "..." }
    React-->>User: Render formatted chat bubble
```

---

## 4. Key Implementation Features & Security Constraints

* **Offline Context Building:** Employee records NEVER leave the internal network during the search phase. Only the retrieved, highly specific context chunks are sent to the LLM.
* **Semantic Guardrails:** The Python engine calculates vector distance metrics to measure topic relevance. The Node.js server actively drops any data that exceeds a distance threshold of `1.95`, effectively preventing the AI from processing completely orthogonal topics.
* **Prompt Engineering Limits:** The `systemPrompt` explicitly commands the LLM: *"Do NOT use any external knowledge. If the context does not provide the answer, or if the question is unrelated to HR and employee policies, you must reply exactly with: 'I can only answer questions related to the company's HR and employee policies.'"*
* **Dynamic Content Extraction:** Raw tabular CSV data is intelligently converted into structured rich-text paragraphs before embedding, drastically improving the vector engine's ability to semantically match conversational questions against hard metrics.
