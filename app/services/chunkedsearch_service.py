from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer, CrossEncoder
from app.services.settings import get_settings
from app.services.opensearch_connector import OpenSearchConnector
import uuid

settings = get_settings()

CHUNKED_INDEX_NAME = getattr(settings, "CHUNKED_INDEX_NAME", "chunked_documents")

# Models
EMBEDDING_MODEL = SentenceTransformer(settings.LOCAL_EMBEDDING_MODEL)
CROSS_ENCODER_MODEL = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

connector = OpenSearchConnector()
client = connector.get_client()

# CONFIG (CHARACTER-BASED CHUNKING)
CHUNK_SIZE = 200
CHUNK_OVERLAP = 50


# -----------------------------
# INDEX CREATION
# -----------------------------
def ensure_chunked_index():
    if client.indices.exists(index=CHUNKED_INDEX_NAME):
        return

    client.indices.create(
        index=CHUNKED_INDEX_NAME,
        body={
            "settings": {
                "index.knn": True
            },
            "mappings": {
                "properties": {
                    "parent_id": {"type": "keyword"},
                    "chunk_id": {"type": "keyword"},
                    "chunk_index": {"type": "integer"},
                    "chunk_text": {"type": "text"},
                    "embedding": {
                        "type": "knn_vector",
                        "dimension": 384
                    },
                    "tags": {"type": "keyword"}
                }
            }
        }
    )


# -----------------------------
# CHUNKING FUNCTION (FIXED)
# -----------------------------
def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """
    Character-based chunking with overlap (RAG-friendly)
    """
    if not text:
        return []

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


# -----------------------------
# INDEX SINGLE DOCUMENT
# -----------------------------
def index_chunked_document(doc: Dict[str, Any]):
    ensure_chunked_index()

    # Better text structure
    title = doc.get("title", "")
    content = doc.get("content", "")
    text = f"{title}. {content}"

    chunks = chunk_text(text)

    results = []

    for idx, chunk in enumerate(chunks):
        embedding = EMBEDDING_MODEL.encode(chunk)

        chunk_id = f"{doc['id']}_chunk_{idx}"

        body = {
            "parent_id": doc["id"],
            "chunk_id": chunk_id,
            "chunk_index": idx,
            "chunk_text": chunk,
            "embedding": embedding.tolist(),
            "tags": doc.get("tags", [])
        }

        client.index(
            index=CHUNKED_INDEX_NAME,
            id=chunk_id,
            body=body,
            refresh=True
        )

        results.append(chunk_id)

    return {
        "parent_id": doc["id"],
        "chunks_indexed": len(results)
    }


# -----------------------------
# BULK INDEXING
# -----------------------------
def index_chunked_documents(docs: List[Dict[str, Any]]):
    ensure_chunked_index()

    results = []

    for doc in docs:
        try:
            res = index_chunked_document(doc)
            results.append({
                "id": doc["id"],
                "status": "indexed",
                "chunks": res["chunks_indexed"]
            })
        except Exception as e:
            results.append({
                "id": doc.get("id", str(uuid.uuid4())),
                "status": "error",
                "error": str(e)
            })

    return {
        "total": len(results),
        "results": results
    }


# -----------------------------
# SEMANTIC SEARCH + RERANK
# -----------------------------
def search_chunked_documents(query: str, top_k: int = 5, rerank_k: int = 20):

    # Step 1: Query embedding
    query_embedding = EMBEDDING_MODEL.encode(query).tolist()

    body = {
        "size": rerank_k,
        "query": {
            "knn": {
                "embedding": {
                    "vector": query_embedding,
                    "k": rerank_k
                }
            }
        }
    }

    resp = client.search(index=CHUNKED_INDEX_NAME, body=body)
    hits = resp["hits"]["hits"]

    if not hits:
        return {"results": [], "total": 0}

    # Step 2: Cross-encoder reranking
    chunk_texts = [h["_source"]["chunk_text"] for h in hits]

    cross_inputs = [[query, chunk] for chunk in chunk_texts]
    scores = CROSS_ENCODER_MODEL.predict(cross_inputs)

    reranked = sorted(
        zip(hits, scores),
        key=lambda x: x[1],
        reverse=True
    )[:top_k]

    results = []

    for hit, score in reranked:
        src = hit["_source"]

        results.append({
            "parent_id": src["parent_id"],
            "chunk_id": src["chunk_id"],
            "chunk_index": src["chunk_index"],
            "chunk_text": src["chunk_text"],
            "rerank_score": float(score)
        })

    return {
        "total": len(results),
        "results": results
    }


# -----------------------------
# DEBUG: VIEW ALL CHUNKS
# -----------------------------
def get_all_chunked_documents():
    resp = client.search(
        index=CHUNKED_INDEX_NAME,
        body={"query": {"match_all": {}}},
        size=1000
    )

    return {
        "total": resp["hits"]["total"]["value"],
        "results": [hit["_source"] for hit in resp["hits"]["hits"]]
    }

def delete_document_chunks(doc_id: str):
    """
    Delete all chunks of a document using parent_id
    """
    return client.delete_by_query(
        index=CHUNKED_INDEX_NAME,
        body={
            "query": {
                "term": {
                    "parent_id": doc_id
                }
            }
        },
        refresh=True
    )    


def update_chunked_document(doc: Dict[str, Any]):
    """
    Update a document in chunked semantic index:
    1. Delete old chunks
    2. Re-chunk new content
    3. Re-index everything
    """

    if "id" not in doc:
        raise ValueError("Document must have an 'id' field")

    doc_id = doc["id"]

    try:
        # Step 1: delete old chunks
        delete_document_chunks(doc_id)

        # Step 2: re-index with updated content
        result = index_chunked_document(doc)

        return {
            "status": "success",
            "message": "Document updated successfully",
            "document_id": doc_id,
            "chunks_created": result["chunks_indexed"]
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "document_id": doc_id
        }    