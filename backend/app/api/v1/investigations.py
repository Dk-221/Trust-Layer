from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.investigation import Investigation, InvestigationTimeline, InvestigationEvidence
from app.schemas.investigation import (
    InvestigationResponse,
    InvestigationCreate,
    InvestigationUpdate,
    AiAssistantRequest,
    AiAssistantResponse,
)
from app.services.investigation_service import (
    get_investigation,
    list_investigations,
    update_investigation,
    run_investigation_assistant,
)

router = APIRouter(prefix="/investigations", tags=["Investigations"])


@router.get("", response_model=List[InvestigationResponse])
def get_all_investigations(db: Session = Depends(get_db)):
    return list_investigations(db)


@router.get("/active", response_model=InvestigationResponse)
def get_primary_investigation(db: Session = Depends(get_db)):
    inv = get_investigation(db)
    if not inv:
        raise HTTPException(status_code=404, detail="No active investigation found.")
    return inv


@router.get("/{investigation_id}", response_model=InvestigationResponse)
def get_investigation_by_id(investigation_id: str, db: Session = Depends(get_db)):
    inv = get_investigation(db, investigation_id)
    if not inv:
        raise HTTPException(status_code=404, detail=f"Investigation '{investigation_id}' not found.")
    return inv


@router.patch("/{investigation_id}", response_model=InvestigationResponse)
def patch_investigation(
    investigation_id: str,
    update_data: InvestigationUpdate,
    db: Session = Depends(get_db),
):
    inv = update_investigation(db, investigation_id, update_data)
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found.")
    return inv


@router.post("/assistant", response_model=AiAssistantResponse)
def query_ai_assistant(
    request: AiAssistantRequest,
    db: Session = Depends(get_db),
):
    res = run_investigation_assistant(db, prompt=request.prompt, investigation_id=request.investigation_id)
    return AiAssistantResponse(
        prompt=res["prompt"],
        analysis=res["analysis"],
        model=res["model"],
        disclaimer=res["disclaimer"],
    )
