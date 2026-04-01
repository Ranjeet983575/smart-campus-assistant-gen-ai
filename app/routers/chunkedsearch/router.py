from fastapi import APIRouter, Query
from typing import List, Dict, Any
from app.services.chunkedsearch_service import (
    index_chunked_documents,
    search_chunked_documents,
    get_all_chunked_documents,
    update_chunked_document
)


router = APIRouter()

@router.post("/index", summary="Batch index documents with chunking")
def index_documents_api(docs: List[Dict[str, Any]]):
    return index_chunked_documents(docs)

@router.post("/search", summary="Semantic search with chunking and reranking")
def search_documents_api(query: str = Query(..., description="Search query"), top_k: int = 10, rerank_k: int = 20):
    return search_chunked_documents(query, top_k=top_k, rerank_k=rerank_k)

@router.get("/all", summary="Get all chunked documents")
def get_all_chunked_documents_api():
    return get_all_chunked_documents()

@router.put("/documents/{doc_id}")
def update_document(doc_id: str, doc: Dict[str, Any]):
    doc["id"] = doc_id
    return update_chunked_document(doc)
