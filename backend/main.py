import os
from typing import List, Optional

from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

import db
import ingest
import query
from models import ChatHistoryItem, HistoryResponse, IngestResponse, QueryRequest, QueryResponse

app = FastAPI(title="Local RAG Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    db.init_db()


@app.post("/api/ingest", response_model=IngestResponse)
async def ingest_content(
    paste_text: Optional[str] = Form(None),
    files: Optional[List[UploadFile]] = File(None),
):
    if not paste_text and not files:
        raise HTTPException(status_code=400, detail="Provide paste_text or upload at least one file.")

    document_count = 0
    chunk_count = 0

    if paste_text:
        chunks_added = ingest.ingest_text(paste_text)
        document_count += 1
        chunk_count += chunks_added

    if files:
        for upload in files:
            contents = await upload.read()
            chunks_added = ingest.ingest_uploaded_file(contents, upload.filename)
            if chunks_added is not None:
                document_count += 1
                chunk_count += chunks_added

    return IngestResponse(documents_added=document_count, chunks_added=chunk_count)


@app.post("/api/query", response_model=QueryResponse)
def query_question(request: QueryRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    contexts = query.retrieve_relevant_chunks(request.question)
    answer = query.generate_answer(request.question, contexts)
    db.save_chat_history(request.question, answer)

    return QueryResponse(answer=answer, sources=contexts)


@app.get("/api/history", response_model=HistoryResponse)
def get_history():
    history = db.load_history()
    return HistoryResponse(history=[ChatHistoryItem(**item) for item in history])


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
