from typing import List

from pydantic import BaseModel


class IngestResponse(BaseModel):
    documents_added: int
    chunks_added: int


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    answer: str
    sources: List[str]


class ChatHistoryItem(BaseModel):
    id: int
    question: str
    answer: str
    created_at: str


class HistoryResponse(BaseModel):
    history: List[ChatHistoryItem]
