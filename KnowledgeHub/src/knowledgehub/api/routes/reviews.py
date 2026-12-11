from datetime import datetime, timezone
import uuid
from fastapi import APIRouter, HTTPException

from knowledgehub.api.dependencies import get_review_store, log_audit_event
from knowledgehub.schemas.review import ReviewCreateRequest, ReviewDecisionRequest, ReviewItem

router = APIRouter(prefix="/reviews", tags=["Human Reviews"])


@router.get("/pending")
def list_reviews():
    store = get_review_store()
    return {"reviews": list(store.values())}


@router.post("/create", response_model=ReviewItem)
def create_review(payload: ReviewCreateRequest):
    store = get_review_store()
    review_id = f"REV-{uuid.uuid4().hex[:8].upper()}"
    item = {
        "review_id": review_id,
        "claim_id": payload.claim_id,
        "summary": payload.summary,
        "proposed_action": payload.proposed_action,
        "status": "pending",
        "reviewer_notes": None,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": None,
    }
    store[review_id] = item
    log_audit_event("reviews.create", f"review_id={review_id} claim_id={payload.claim_id}")
    return ReviewItem(**item)


@router.post("/decide", response_model=ReviewItem)
def decide_review(payload: ReviewDecisionRequest):
    store = get_review_store()
    if payload.review_id not in store:
        raise HTTPException(status_code=404, detail=f"Review {payload.review_id} not found")
    item = store[payload.review_id]
    item["status"] = payload.decision
    item["reviewer_notes"] = payload.reviewer_notes
    item["updated_at"] = datetime.now(timezone.utc).isoformat()
    log_audit_event("reviews.decide", f"review_id={payload.review_id} decision={payload.decision}")
    return ReviewItem(**item)
