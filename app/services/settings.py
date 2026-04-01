from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    SEMANTIC_INDEX_NAME: str = "semantic_documents"
    OPENSEARCH_HOST: str = "localhost"
    OPENSEARCH_PORT: int = 9200
    OPENSEARCH_USER: str = "admin"
    OPENSEARCH_PASS: str = "Ranjeet@123#"
    OPENSEARCH_INDEX: str = "campus_documents"
    OPENSEARCH_USE_SSL: bool = False
    OPENSEARCH_VERIFY_CERTS: bool = False
    HYBRID_INDEX_NAME: str = "hybrid_documents"
    CHUNKED_INDEX_NAME: str = "chunked_documents"

    # Local embedding model (sentence-transformers)
    LOCAL_EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

@lru_cache
def get_settings() -> Settings:
    return Settings()
