from typing import Literal

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from backend.app.approvals.service import (
    create_approval,
    get_approval,
    list_approvals,
    decide_approval
)
from backend.app.security.firewall import inspect_prompt


router = APIRouter(
    prefix="/v1/approvals",
    tags=["Human Approval"]
)


class ApprovalRequest(BaseModel):

    tool: str = Field(min_length=1, max_length=100)
    description: str = Field(
        min_length=1,
        max_length=2000
    )


class ApprovalDecision(BaseModel):

    decision: Literal["approved", "rejected"]


@router.post("", status_code=201)
def request_approval(request: ApprovalRequest):

    if not inspect_prompt(request.description)["allowed"]:
        raise HTTPException(
            status_code=403,
            detail="Blocked by security policy"
        )

    try:
        return create_approval(
            request.tool,
            request.description
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get("")
def approvals(
    limit: int = Query(default=50, ge=1, le=500)
):

    records = list_approvals(limit)

    return {
        "count": len(records),
        "approvals": records
    }


@router.get("/{approval_id}")
def approval_details(approval_id: str):

    record = get_approval(approval_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Approval not found"
        )

    return record


@router.post("/{approval_id}/decision")
def approval_decision(
    approval_id: str,
    request: ApprovalDecision
):

    try:
        return decide_approval(
            approval_id,
            request.decision
        )

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )
