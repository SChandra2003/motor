from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ClaimAssessRequest(BaseModel):
    claim_id: str = Field(..., min_length=1, description="Claim ID (e.g., CLM-001)")


class ClaimAssessResponse(BaseModel):
    claim_id: str
    claim_details: Dict[str, Any] = Field(default_factory=dict)
    coverage_result: Optional[Dict[str, Any]] = None
    repair_estimate: Optional[Dict[str, Any]] = None


class AgentChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User message for the tool-enabled claims agent")


class AgentChatResponse(BaseModel):
    reply: str
    tool_calls_count: int = 0


class SupervisorRequest(BaseModel):
    request: str = Field(..., min_length=1, description="Question for the multi-agent assessment coordinator")


class SupervisorResponse(BaseModel):
    selected_worker: str
    response: str


class PlanRequest(BaseModel):
    question: str = Field(..., min_length=1, description="User request to generate a bounded execution plan for")


class PlanStepOut(BaseModel):
    action: str
    reason: str


class PlanResponse(BaseModel):
    steps: List[PlanStepOut] = Field(default_factory=list)
