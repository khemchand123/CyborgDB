from typing import List, Optional, Any
from dataclasses import dataclass


@dataclass
class Model:
    id: str
    name: str
    description: Optional[str] = None


@dataclass
class QueryRequest:
    query: str


@dataclass
class QueryResponse:
    results: List[Any]
    error: Optional[str] = None
