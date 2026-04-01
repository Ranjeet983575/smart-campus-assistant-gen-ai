from pydantic import BaseModel
from typing import List, Optional

class Document(BaseModel):
    id: str
    title: str
    content: str
    tags: Optional[List[str]] = None

class SearchQuery(BaseModel):
    query: str
    size: int = 10
