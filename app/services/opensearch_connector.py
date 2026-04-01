import os
from opensearchpy import OpenSearch

class OpenSearchConnector:
    def __init__(self):
        from app.services.settings import get_settings
        settings = get_settings()
        self.host = settings.OPENSEARCH_HOST
        self.port = settings.OPENSEARCH_PORT
        self.user = settings.OPENSEARCH_USER
        self.password = settings.OPENSEARCH_PASS
        self.index = settings.OPENSEARCH_INDEX
        self.use_ssl = settings.OPENSEARCH_USE_SSL
        self.verify_certs = settings.OPENSEARCH_VERIFY_CERTS

    def log_config(self):
        print(f"Connected to OpenSearch at {self.host}:{self.port} with SSL={self.use_ssl} and verify_certs={self.verify_certs}", flush=True)
        print(f"Using index: {self.index}", flush=True)
        print(f"OpenSearch auth: user={self.user}, pass={'*' * len(self.password)}", flush=True)

    def get_client(self):
        client = OpenSearch(
            hosts=[{"host": self.host, "port": self.port}],
            http_compress=True,
            http_auth=(self.user, self.password),
            use_ssl=self.use_ssl,
            scheme='https',
            verify_certs=self.verify_certs,
            headers={"Content-Type": "application/json"}
        )
        return client
