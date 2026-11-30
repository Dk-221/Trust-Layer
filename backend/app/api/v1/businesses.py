from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.business import BusinessEntity
from app.schemas.business import BusinessEntityResponse, BusinessEntityCreate, VerificationQueueSummary
from app.services.business_service import get_verification_queue

router = APIRouter(prefix="/businesses", tags=["Business Verification"])


@router.get("", response_model=List[BusinessEntityResponse])
def list_businesses(db: Session = Depends(get_db)):
    return db.query(BusinessEntity).all()


@router.get("/queue", response_model=VerificationQueueSummary)
def get_kyb_queue(db: Session = Depends(get_db)):
    return get_verification_queue(db)


@router.post("", response_model=BusinessEntityResponse, status_code=status.HTTP_201_CREATED)
def create_business_entity(data: BusinessEntityCreate, db: Session = Depends(get_db)):
    biz = BusinessEntity(
        customer_id=data.customer_id,
        company_name=data.company_name,
        registration_number=data.registration_number,
        jurisdiction=data.jurisdiction,
        entity_type=data.entity_type,
        tax_id=data.tax_id,
        stage=data.stage,
        stage_detail=data.stage_detail,
        ubo_info=data.ubo_info,
        status=data.status,
    )
    db.add(biz)
    db.commit()
    db.refresh(biz)
    return biz
