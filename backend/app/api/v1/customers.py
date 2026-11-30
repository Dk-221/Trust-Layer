import math
from typing import List, Optional, Union
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.customer import Customer
from app.models.audit import AuditLog
from app.schemas.customer import CustomerResponse, CustomerCreate, CustomerUpdate, CustomerDetailResponse, CustomerPaginatedResponse
from app.services.customer_service import get_customers_paginated, get_customer_detail, create_customer

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("", response_model=Union[List[CustomerResponse], CustomerPaginatedResponse])
def get_customers(
    query: Optional[str] = Query(None, alias="q"),
    filter: Optional[str] = None,
    sortBy: str = Query("created", alias="sort_by"),
    sortDirection: str = Query("desc", alias="sort_direction"),
    page: Optional[int] = None,
    pageSize: int = Query(20, alias="page_size"),
    paginated: bool = Query(False),
    db: Session = Depends(get_db),
):
    if page is not None or paginated:
        actual_page = page or 1
        items, total = get_customers_paginated(
            db=db,
            query_str=query,
            filter_val=filter,
            sort_by=sortBy,
            sort_dir=sortDirection,
            page=actual_page,
            page_size=pageSize,
        )
        return CustomerPaginatedResponse(
            items=[CustomerResponse.model_validate(c) for c in items],
            total=total,
            page=actual_page,
            pages=math.ceil(total / pageSize) if total > 0 else 1,
            page_size=pageSize,
        )

    # Return full list for direct frontend integration
    items, _ = get_customers_paginated(
        db=db,
        query_str=query,
        filter_val=filter,
        sort_by=sortBy,
        sort_dir=sortDirection,
        page=1,
        page_size=1000,
    )
    return [CustomerResponse.model_validate(c) for c in items]


@router.post("", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def add_customer(
    data: CustomerCreate,
    db: Session = Depends(get_db),
):
    customer = create_customer(db=db, data=data)
    return CustomerResponse.model_validate(customer)


@router.get("/{customer_id}", response_model=CustomerDetailResponse)
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    detail = get_customer_detail(db, customer_id)
    if not detail:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID '{customer_id}' not found.",
        )
    return detail


@router.patch("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: str,
    data: CustomerUpdate,
    db: Session = Depends(get_db),
):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    if data.name is not None:
        customer.name = data.name
    if data.email is not None:
        customer.email = data.email
    if data.country is not None:
        customer.country = data.country
    if data.company is not None:
        customer.company = data.company
    if data.status is not None:
        customer.status = data.status
    if data.risk is not None:
        customer.risk = data.risk
    if data.score is not None:
        customer.score = data.score

    audit = AuditLog(
        user_name="Sarah Mitchell",
        action="Updated customer profile",
        resource=f"{customer.id} · {customer.name}",
        time_str="Just now",
        ip="10.24.8.116",
        detail="Customer profile fields updated."
    )
    db.add(audit)
    db.commit()
    db.refresh(customer)
    return CustomerResponse.model_validate(customer)


@router.delete("/{customer_id}")
def delete_customer(customer_id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    audit = AuditLog(
        user_name="Sarah Mitchell",
        action="Deactivated customer",
        resource=f"{customer.id} · {customer.name}",
        time_str="Just now",
        ip="10.24.8.116",
        detail="Customer account deactivated from portfolio."
    )
    db.add(audit)
    db.delete(customer)
    db.commit()
    return {"message": f"Customer '{customer_id}' removed.", "id": customer_id}
