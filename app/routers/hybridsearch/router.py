from fastapi import APIRouter, Path, Query
from app.models.fulltextsearch import Document, SearchQuery
from app.services.hybridsearch_service import index_hybrid_documents, hybrid_search_documents, get_hybrid_document_by_id, get_all_hybrid_documents
from typing import List

router = APIRouter()

@router.post("/index", summary="Batch index documents for hybrid search")
def index_documents_api(docs: List[Document]):
    return index_hybrid_documents(docs)

@router.post("/search", summary="Hybrid search (fulltext + semantic)")
def search_documents_api(query: SearchQuery):
    return hybrid_search_documents(query)

@router.get("/get/{doc_id}", summary="Get a document by ID from OpenSearch (hybrid)")
def get_document_api(doc_id: str = Path(..., description="Document ID")):
    return get_hybrid_document_by_id(doc_id)

@router.get("/all", summary="Get all documents in the hybrid index")
def get_all_documents_api():
    return get_all_hybrid_documents()
