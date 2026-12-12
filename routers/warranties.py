
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import date

from dependencies import get_db
from models import Warranty
from schemas import WarrantyCreate, WarrantyUpdate, WarrantyResponse

router = APIRouter(
    prefix="/warranties",
    tags=["Warranties"]
)

WARRANTY_STATUSES = [
    "Active",
    "Expired",
    "Claimed",
    "Cancelled"
]


# CREATE WARRANTY
@router.post("/", response_model=WarrantyResponse, status_code=status.HTTP_201_CREATED)
def create_warranty(
    warranty: WarrantyCreate,
    db: Session = Depends(get_db)
):

    # Validate purchase and expiry dates
    if warranty.expiry_date <= warranty.purchase_date:
        raise HTTPException(
            status_code=400,
            detail="Expiry date must be after purchase date"
        )

    new_warranty = Warranty(
        product_id=warranty.product_id,
        product_name=warranty.product_name,
        imei=warranty.imei,
        customer_name=warranty.customer_name,
        customer_phone=warranty.customer_phone,
        purchase_date=warranty.purchase_date,
        expiry_date=warranty.expiry_date,
        warranty_period=warranty.warranty_period
    )

    db.add(new_warranty)
    db.commit()
    db.refresh(new_warranty)

    return new_warranty


# GET ALL WARRANTIES
@router.get("/", response_model=list[WarrantyResponse])
def get_all_warranties(db: Session = Depends(get_db)):

    warranties = db.query(Warranty).order_by(
        Warranty.warranty_id.desc()
    ).all()

    return warranties


# GET WARRANTIES BY STATUS
# Keep this route before /{warranty_id}
@router.get("/status/{warranty_status}", response_model=list[WarrantyResponse])
def get_warranties_by_status(
    warranty_status: str,
    db: Session = Depends(get_db)
):

    if warranty_status not in WARRANTY_STATUSES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Allowed statuses: {WARRANTY_STATUSES}"
        )

    warranties = db.query(Warranty).filter(
        Warranty.warranty_status == warranty_status
    ).all()

    return warranties


# GET WARRANTY BY ID
@router.get("/{warranty_id}", response_model=WarrantyResponse)
def get_warranty_by_id(
    warranty_id: int,
    db: Session = Depends(get_db)
):

    warranty = db.query(Warranty).filter(
        Warranty.warranty_id == warranty_id
    ).first()

    if not warranty:
        raise HTTPException(
            status_code=404,
            detail="Warranty record not found"
        )

    return warranty


# UPDATE WARRANTY
@router.put("/{warranty_id}", response_model=WarrantyResponse)
def update_warranty(
    warranty_id: int,
    warranty_data: WarrantyUpdate,
    db: Session = Depends(get_db)
):

    warranty = db.query(Warranty).filter(
        Warranty.warranty_id == warranty_id
    ).first()

    if not warranty:
        raise HTTPException(
            status_code=404,
            detail="Warranty record not found"
        )

    update_data = warranty_data.model_dump(exclude_unset=True)

    # Validate status
    if "warranty_status" in update_data:
        if update_data["warranty_status"] not in WARRANTY_STATUSES:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid status. Allowed statuses: {WARRANTY_STATUSES}"
            )

    # Validate dates after considering existing values
    purchase_date = update_data.get(
        "purchase_date", warranty.purchase_date
    )
    expiry_date = update_data.get(
        "expiry_date", warranty.expiry_date
    )

    if expiry_date <= purchase_date:
        raise HTTPException(
            status_code=400,
            detail="Expiry date must be after purchase date"
        )

    # Automatically expire warranties past their expiry date
    if (
        expiry_date < date.today()
        and update_data.get("warranty_status", warranty.warranty_status) == "Active"
    ):
        update_data["warranty_status"] = "Expired"

    for key, value in update_data.items():
        setattr(warranty, key, value)

    db.commit()
    db.refresh(warranty)

    return warranty


# DELETE WARRANTY
@router.delete("/{warranty_id}")
def delete_warranty(
    warranty_id: int,
    db: Session = Depends(get_db)
):

    warranty = db.query(Warranty).filter(
        Warranty.warranty_id == warranty_id
    ).first()

    if not warranty:
        raise HTTPException(
            status_code=404,
            detail="Warranty record not found"
        )

    db.delete(warranty)
    db.commit()

    return {
        "message": "Warranty record deleted successfully",
        "warranty_id": warranty_id
    }
