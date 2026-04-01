from typing import List, Dict, Any
from app.models.fulltextsearch import Document, SearchQuery

from app.services.opensearch_connector import OpenSearchConnector
from app.services.semanticsearch_service import get_local_embedding
from fastapi import HTTPException
from app.services.settings import get_settings

connector = OpenSearchConnector()
client = connector.get_client()
settings = get_settings()

HYBRID_INDEX_NAME = settings.HYBRID_INDEX_NAME

def index_hybrid_document(doc: Document):
    text = f"{doc.title} {doc.content}"
    embedding = get_local_embedding(text)
    if not embedding or not isinstance(embedding, list):
        raise ValueError("Invalid embedding generated")
    body = doc.dict()
    body["embedding"] = embedding
    resp = client.index(index=HYBRID_INDEX_NAME, id=doc.id, body=body)
    if resp.get("result") not in ("created", "updated"):
        raise HTTPException(status_code=500, detail="Failed to index document in hybrid index")
    return {"result": "indexed", "id": doc.id}

def index_hybrid_documents(docs: List[Document]):
    results = []
    for doc in docs:
        try:
            result = index_hybrid_document(doc)
            results.append({"id": doc.id, "result": "indexed"})
        except Exception as e:
            results.append({"id": doc.id, "result": "error", "error": str(e)})
    return {"results": results, "total": len(results)}

# Hybrid search: combine fulltext and semantic results


# Hybrid search within the hybrid index (fulltext + semantic)
def hybrid_search_documents(query: SearchQuery) -> Dict[str, Any]:
    # Fulltext search
    body_fulltext = {
        "query": {
            "multi_match": {
                "query": query.query,
                "fields": ["title", "content", "tags"]
            }
        },
        "size": query.size
    }
    resp_fulltext = client.search(index=HYBRID_INDEX_NAME, body=body_fulltext)
    fulltext_hits = {hit["_source"]["id"]: hit["_source"] for hit in resp_fulltext["hits"]["hits"]}
    # Semantic search
    embedding = get_local_embedding(query.query)
    body_semantic = {
        "size": query.size,
        "query": {
            "knn": {
                "embedding": {
                    "vector": embedding,
                    "k": query.size
                }
            }
        }
    }
    resp_semantic = client.search(index=HYBRID_INDEX_NAME, body=body_semantic)
    semantic_hits = {hit["_source"]["id"]: hit["_source"] for hit in resp_semantic["hits"]["hits"]}
    # Merge results (union, prioritize by fulltext, then semantic)
    seen = set()
    results = []
    for doc_id in list(fulltext_hits.keys()) + list(semantic_hits.keys()):
        if doc_id not in seen:
            seen.add(doc_id)
            results.append(fulltext_hits.get(doc_id) or semantic_hits.get(doc_id))
    return {"results": results, "total": len(results)}


# Get document by ID (from hybrid index)
def get_hybrid_document_by_id(doc_id: str):
    resp = client.get(index=HYBRID_INDEX_NAME, id=doc_id, ignore=[404])
    if not resp.get('found'):
        raise HTTPException(status_code=404, detail="Document not found")
    return resp['_source']


# Get all documents (from hybrid index)
def get_all_hybrid_documents():
    body = {"query": {"match_all": {}}, "size": 10000}
    resp = client.search(index=HYBRID_INDEX_NAME, body=body)
    hits = [hit["_source"] for hit in resp["hits"]["hits"]]
    return {"results": hits, "total": resp["hits"]["total"]["value"]}
