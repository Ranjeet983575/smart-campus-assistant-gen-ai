from fastapi import APIRouter
from app.models.fulltextsearch import Document
from app.services.semanticsearch_service import index_semantic_document, index_semantic_documents, search_semantic_documents, get_semantic_document_by_id, get_all_semantic_documents
from fastapi import Path, Query

router = APIRouter()

from typing import List

@router.post("/index", summary="Batch index documents for semantic search")
def index_documents_api(docs: List[Document]):
    return index_semantic_documents(docs)

@router.post("/search", summary="Semantic search documents")
def search_documents_api(query: str = Query(...), size: int = Query(10)):
    return search_semantic_documents(query, size)

@router.get("/get/{doc_id}", summary="Get a document by ID from OpenSearch (semantic)")
def get_document_api(doc_id: str = Path(..., description="Document ID")):
    return get_semantic_document_by_id(doc_id)

@router.get("/all", summary="Get all documents in the semantic index")
def get_all_documents_api():
    return get_all_semantic_documents()
