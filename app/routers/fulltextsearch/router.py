from fastapi import APIRouter
from app.models.fulltextsearch import Document, SearchQuery
from app.services.fulltextsearch_service import index_document, index_documents, search_documents, get_document_by_id, get_all_documents
from fastapi import Path

router = APIRouter()

from typing import List

@router.post("/index", summary="Batch index documents for fulltext search")
def index_documents_api(docs: List[Document]):
    return index_documents(docs)

@router.post("/search", summary="Fulltext search documents")
def search_documents_api(query: SearchQuery):
    return search_documents(query)

@router.get("/get/{doc_id}", summary="Get a document by ID from OpenSearch")
def get_document_api(doc_id: str = Path(..., description="Document ID")):
    return get_document_by_id(doc_id)

@router.get("/all/{index_name}", summary="Get all documents in the index")
def get_all_documents_api(index_name: str = Path(..., description="Index name")):
    return get_all_documents(index_name)
