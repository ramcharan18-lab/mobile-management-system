
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from dependencies import get_db
from models import Customer
from schemas import CustomerCreate, CustomerUpdate, CustomerResponse


router = APIRouter(
    prefix="/customers",
    tags=["Customers"]
)


# ==================================
# 1. ADD CUSTOMER
# POST /customers/
# ==================================

@router.post("/", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def add_customer(customer: CustomerCreate, db: Session = Depends(get_db)):

    existing_customer = db.query(Customer).filter(
        Customer.email == customer.email
    ).first()

    if existing_customer:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    new_customer = Customer(**customer.model_dump())

    try:
        db.add(new_customer)
        db.commit()
        db.refresh(new_customer)
        return new_customer

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Customer email already exists"
        )


# ==================================
# 2. GET ALL CUSTOMERS
# GET /customers/
# ==================================

@router.get("/", response_model=list[CustomerResponse])
def get_all_customers(db: Session = Depends(get_db)):

    customers = db.query(Customer).all()

    return customers


# ==================================
# 3. GET CUSTOMER BY ID
# GET /customers/{customer_id}
# ==================================

@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer_by_id(
    customer_id: int,
    db: Session = Depends(get_db)
):

    customer = db.query(Customer).filter(
        Customer.customer_id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customer


# ==================================
# 4. UPDATE CUSTOMER
# PUT /customers/{customer_id}
# ==================================

@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: int,
    customer_data: CustomerUpdate,
    db: Session = Depends(get_db)
):

    customer = db.query(Customer).filter(
        Customer.customer_id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    update_data = customer_data.model_dump(exclude_unset=True)

    if "email" in update_data:
        existing_customer = db.query(Customer).filter(
            Customer.email == update_data["email"],
            Customer.customer_id != customer_id
        ).first()

        if existing_customer:
            raise HTTPException(
                status_code=400,
                detail="Email already registered by another customer"
            )

    for key, value in update_data.items():
        setattr(customer, key, value)

    try:
        db.commit()
        db.refresh(customer)
        return customer

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Customer email already exists"
        )


# ==================================
# 5. DELETE CUSTOMER
# DELETE /customers/{customer_id}
# ==================================

@router.delete("/{customer_id}")
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db)
):

    customer = db.query(Customer).filter(
        Customer.customer_id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    db.delete(customer)
    db.commit()

    return {
        "message": "Customer deleted successfully",
        "customer_id": customer_id
    }


# ==================================
# 6. SEARCH CUSTOMERS
# GET /customers/search/
# ==================================

@router.get("/search/", response_model=list[CustomerResponse])
def search_customers(
    keyword: str,
    db: Session = Depends(get_db)
):

    customers = db.query(Customer).filter(
        (Customer.name.ilike(f"%{keyword}%")) |
        (Customer.email.ilike(f"%{keyword}%")) |
        (Customer.phone.ilike(f"%{keyword}%"))
    ).all()

    return customers
