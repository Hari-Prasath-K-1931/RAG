# Local RAG Chatbot

This project is a local retrieval-augmented generation chatbot built with Next.js frontend and FastAPI backend.

## Features

- SQLite database persistence in `DB.db`
- Document ingestion by paste or file upload
- Embeddings generated locally with `sentence-transformers`
- Answer generation using free local model inference via `transformers`
- Persistent chat history stored in SQLite

## Backend setup

1. Create and activate a Python virtual environment.
2. Install dependencies:

```bash
pip install -r backend/requirements.txt
```

3. Run the backend:

```bash
python backend/main.py
```

The FastAPI service will start on `http://localhost:8000` and automatically initialize the SQLite schema in `DB.db`.

## Frontend setup

1. Install Node dependencies:

```bash
npm install
```

2. Start the Next.js app:

```bash
npm run dev
```

3. Open `http://localhost:3000`

## Usage

- Ingest pasted text or upload documents to build the retrieval database.
- Ask questions in the chat panel.
- View chat history loaded from SQLite.

## Notes

- The backend uses `distilgpt2` for local text generation. If you want a stronger local model, update `backend/query.py` with a larger open-source model name.
- No paid AI APIs are required.
