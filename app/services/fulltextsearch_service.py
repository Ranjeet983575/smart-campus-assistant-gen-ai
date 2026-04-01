from opensearchpy import OpenSearch
from app.models.fulltextsearch import Document, SearchQuery
from fastapi import HTTPException
from app.services.opensearch_connector import OpenSearchConnector
from typing import List

connector = OpenSearchConnector()
client = connector.get_client()
connector.log_config()
print(client.info())

INDEX_NAME = connector.index


def index_document(doc: Document):
    resp = client.index(index=INDEX_NAME, id=doc.id, body=doc.dict())
    if resp.get("result") not in ("created", "updated"):
        raise HTTPException(status_code=500, detail="Failed to index document")
    return {"result": resp["result"], "id": doc.id}

# Batch index documents for fulltext search
def index_documents(docs: List[Document]):
    results = []
    for doc in docs:
        try:
            result = index_document(doc)
            results.append({"id": doc.id, "result": "indexed"})
        except Exception as e:
            results.append({"id": doc.id, "result": "error", "error": str(e)})
    return {"results": results, "total": len(results)}

def get_document_by_id(doc_id: str):
    resp = client.get(index=INDEX_NAME, id=doc_id, ignore=[404])
    if not resp.get('found'):
        raise HTTPException(status_code=404, detail="Document not found")
    return resp['_source']

def search_documents(query: SearchQuery):
    body = {
        "query": {
            "multi_match": {
                "query": query.query,
                "fields": ["title", "content", "tags"]
            }
        },
        "size": query.size
    }
    resp = client.search(index=INDEX_NAME, body=body)
    hits = [hit["_source"] for hit in resp["hits"]["hits"]]
    return {"results": hits, "total": resp["hits"]["total"]["value"]}

def get_all_documents(index_name: str = INDEX_NAME):
    body = {
        "query": {"match_all": {}},
        "size": 10000  # adjust as needed for your use case
    }
    resp = client.search(index=index_name, body=body)
    hits = [hit["_source"] for hit in resp["hits"]["hits"]]
    return {"results": hits, "total": resp["hits"]["total"]["value"]}