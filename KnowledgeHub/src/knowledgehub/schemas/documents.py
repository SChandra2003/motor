from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class KnowledgeQueryRequest(BaseModel):
    question: str = Field(..., min_length=1, description="User question for RAG")
    session_id: str = Field(default="default", description="Conversation session ID")
    access_level: str = Field(default="internal", description="Access level filter (e.g., public, internal, confidential)")
    source_type: Optional[str] = Field(default=None, description="Optional source_type filter (e.g., policy, sop, claim)")


class SourceItem(BaseModel):
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class KnowledgeQueryResponse(BaseModel):
    answer: str
    search_question: str
    sources: List[SourceItem] = Field(default_factory=list)


class RelationshipExtractRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Document text to extract relationships from")
    source: str = Field(default="manual_input", description="Source identifier")


class RelationshipItem(BaseModel):
    subject: str
    relation: str
    object: str
    source: Optional[str] = None


class RelationshipExtractResponse(BaseModel):
    relationships: List[RelationshipItem] = Field(default_factory=list)


class DocumentInfo(BaseModel):
    category: str
    filename: str
    path: str
    size_bytes: int
