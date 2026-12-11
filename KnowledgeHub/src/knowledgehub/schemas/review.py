from typing import Literal, Optional
from pydantic import BaseModel, Field


class ReviewCreateRequest(BaseModel):
    claim_id: str = Field(..., min_length=1)
    summary: str = Field(..., min_length=1)
    proposed_action: str = Field(default="approve_estimate")


class ReviewDecisionRequest(BaseModel):
    review_id: str = Field(..., min_length=1)
    decision: Literal["approved", "rejected", "amended"]
    reviewer_notes: Optional[str] = None


class ReviewItem(BaseModel):
    review_id: str
    claim_id: str
    summary: str
    proposed_action: str
    status: str
    reviewer_notes: Optional[str] = None
    created_at: str
    updated_at: Optional[str] = None
