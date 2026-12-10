# CloudOps Sentinel: Enterprise Incident Response Self-RAG Copilot

A **Self-RAG** copilot for cloud operations and incident response. It searches private runbooks in Pinecone first, grades the retrieved evidence, rewrites weak queries, and uses internet search only when the private knowledge base is not enough.

> Based on the CloudOps Sentinel project by its original author, modified by Kavya Bhalla (migrated from OpenAI to Google Gemini).

## Architecture

```text
User Incident / Follow-up
        ↓
LangGraph SQLite Memory
        ↓
Contextualize Follow-up
        ↓
Decide Retrieval
        ↓
Private Pinecone Knowledge Base
        ↓
Grade Retrieved Documents
   ┌────┴───────────────┐
Relevant             Weak / Missing
   ↓                      ↓
Generate              Rewrite Query
   ↓                      ↓
Check Support      Retry Private KB
   ↓                      ↓
Revise if needed   Internet Search Fallback
   ↓                      ↓
Check Usefulness   Grade Web Evidence
   ↓                      ↓
Final Answer ← Generate ← ─ ┘
        ↓
SQLite Checkpoint / Memory
```

## Tech stack

- **LangGraph**: Self-RAG workflow, conditional routing, persistent thread state
- **Google Gemini** (`gemini-3.5-flash-lite`): routing, query rewriting, generation, grading
- **Gemini Embeddings** (`gemini-embedding-2`, 1024 dimensions): document and query vectors
- **Pinecone**: private runbook / SOP / postmortem knowledge base
- **Tavily**: internet search fallback
- **SQLite**: LangGraph memory and a simple audit database
- **FastAPI**: backend, with an HTML/CSS/JavaScript UI
- **Docker**: deployment packaging

## Project structure

```text
├── app.py
├── data_ingestion.py       # builds the Pinecone knowledge base
├── test.py                 # checks Gemini key, embeddings and chat
├── src/
│   ├── config.py
│   ├── db.py
│   ├── ingestion.py
│   ├── models.py
│   ├── self_rag.py
│   └── vectorstore.py
├── documents/              # initial knowledge documents
├── templates/index.html
├── static/
├── Self-Rag-Code/          # original step-by-step notebooks (still use OpenAI)
├── requirements.txt
├── Dockerfile
└── .env.example
```

## 1. Setup

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your keys:

```env
GEMINI_API_KEY=your_gemini_api_key
PINECONE_API_KEY=your_pinecone_api_key
TAVILY_API_KEY=your_tavily_api_key

GEMINI_MODEL=gemini-3.5-flash-lite
EMBEDDING_MODEL=gemini-embedding-2
EMBEDDING_DIMENSION=1024
PINECONE_INDEX_NAME=cloudops-sentinel-gemini-self-rag
PINECONE_NAMESPACE=incident-runbooks
```

Get a Gemini key at https://aistudio.google.com/apikey.

> Pinecone index dimensions can't be mixed. If you change the embedding model or dimension, use a new index name and ingest again.

## 2. Check the setup

```bash
python test.py
```

It should show the key as `set`, an embedding length of `1024`, and a short chat reply. It never prints your key.

## 3. Build the knowledge base

Put your PDF, TXT, MD or DOCX files in `documents/`, then run:

```bash
python data_ingestion.py
```

This creates or validates the Pinecone index, splits the documents into chunks, embeds them with Gemini and uploads them. Chunk IDs are stable, so running it again updates the vectors instead of duplicating them.

## 4. Run the app

```bash
python app.py
```

Open http://127.0.0.1:8080. Alternatively, `uvicorn app:app --reload` serves on http://127.0.0.1:8000.

## Using the app

- **Existing knowledge:** ask *"Our checkout API is returning 502 errors after deployment. What should the on-call engineer check first?"* The route should show **Private Runbooks**.
- **Memory:** follow up with *"What should I check next if that doesn't work?"* The same `thread_id` reuses the earlier incident context.
- **Upload:** add a PDF, TXT, MD or DOCX in the Runbook Vault, then ask something only that document answers.
- **Internet fallback:** ask about something no runbook covers. After grading and rewriting, the copilot switches to **Internet Search**.

## Notes

- The free Gemini tier is rate-limited, and each question makes several model calls. If you see 429 errors, wait a minute and try again.
- On the free tier, Google may use your content to improve its products. Use sample or non-sensitive documents.
- `.env`, `data/` and `uploads/` are git-ignored. Never commit your keys.