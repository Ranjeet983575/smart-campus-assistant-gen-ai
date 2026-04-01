from sentence_transformers import SentenceTransformer
from typing import List

from app.models.fulltextsearch import Document
from app.services.opensearch_connector import OpenSearchConnector
from fastapi import HTTPException
from app.services.settings import get_settings


# ✅ Load model once (GOOD PRACTICE)
_sentence_transformer_model = SentenceTransformer("all-MiniLM-L6-v2")


def get_local_embedding(text: str) -> List[float]:
    """
    Generate embedding using local model
    """
    embedding = _sentence_transformer_model.encode(text)

    if embedding is None:
        raise ValueError("Embedding generation failed")

    return embedding.tolist()


# ✅ OpenSearch setup
connector = OpenSearchConnector()
client = connector.get_client()
INDEX_NAME = get_settings().SEMANTIC_INDEX_NAME


# ✅ Dynamically detect dimension (BEST PRACTICE)
VECTOR_DIM = len(get_local_embedding("test"))  # should be 384


# ✅ Create index if not exists
if not client.indices.exists(index=INDEX_NAME):
    mapping = {
        "settings": {
            "index.knn": True
        },
        "mappings": {
            "properties": {
                "id": {"type": "keyword"},
                "title": {"type": "text"},
                "content": {"type": "text"},
                "tags": {"type": "keyword"},
                "embedding": {
                    "type": "knn_vector",
                    "dimension": VECTOR_DIM,
                    "method": {
                        "name": "hnsw",
                        "space_type": "cosinesimil",
                        "engine": "faiss"
                    }
                }
            }
        }
    }

    print(f"Creating index with VECTOR_DIM = {VECTOR_DIM}")
    client.indices.create(index=INDEX_NAME, body=mapping)


# ✅ INDEX DOCUMENT
def index_semantic_document(doc: Document):
    text = f"{doc.title} {doc.content}"
    embedding = get_local_embedding(text)
    # ✅ Validation
    if not embedding or not isinstance(embedding, list):
        raise ValueError("Invalid embedding generated")
    if len(embedding) != VECTOR_DIM:
        raise ValueError(f"Embedding dimension mismatch: expected {VECTOR_DIM}, got {len(embedding)}")
    body = doc.dict()
    body["embedding"] = embedding
    try:
        resp = client.index(index=INDEX_NAME, id=doc.id, body=body)
    except Exception as e:
        print("Indexing error:", e)
        raise HTTPException(status_code=500, detail=str(e))
    if resp.get("result") not in ("created", "updated"):
        raise HTTPException(status_code=500, detail="Failed to index document")
    return {
        "result": resp["result"],
        "id": doc.id
    }

# ✅ Batch index documents for semantic search
def index_semantic_documents(docs: List[Document]):
    results = []
    for doc in docs:
        try:
            result = index_semantic_document(doc)
            results.append({"id": doc.id, "result": "indexed"})
        except Exception as e:
            results.append({"id": doc.id, "result": "error", "error": str(e)})
    return {"results": results, "total": len(results)}


# ✅ SEARCH DOCUMENTS (VECTOR SEARCH)
def search_semantic_documents(query: str, size: int = 10):
    embedding = get_local_embedding(query)

    if len(embedding) != VECTOR_DIM:
        raise ValueError("Query embedding dimension mismatch")

    knn_query = {
        "size": size,
        "query": {
            "knn": {
                "embedding": {
                    "vector": embedding,
                    "k": size
                }
            }
        }
    }

    try:
        resp = client.search(index=INDEX_NAME, body=knn_query)
    except Exception as e:
        print("Search error:", e)
        raise HTTPException(status_code=500, detail=str(e))

    hits = [hit["_source"] for hit in resp["hits"]["hits"]]

    return {
        "results": hits,
        "total": resp["hits"]["total"]["value"]
    }


# ✅ GET BY ID
def get_semantic_document_by_id(doc_id: str):
    resp = client.get(index=INDEX_NAME, id=doc_id, ignore=[404])

    if not resp.get("found"):
        raise HTTPException(status_code=404, detail="Document not found")

    return resp["_source"]


# ✅ GET ALL
def get_all_semantic_documents():
    body = {
        "query": {"match_all": {}},
        "size": 10000
    }

    resp = client.search(index=INDEX_NAME, body=body)

    hits = [hit["_source"] for hit in resp["hits"]["hits"]]

    return {
        "results": hits,
        "total": resp["hits"]["total"]["value"]
    }