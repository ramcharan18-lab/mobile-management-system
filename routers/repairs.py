
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from dependencies import get_db
from models import Repair
from schemas import RepairCreate, RepairUpdate, RepairResponse

router = APIRouter(
    prefix="/repairs",
    tags=["Repairs"]
)

REPAIR_STATUSES = [
    "Received",
    "Under Inspection",
    "In Progress",
    "Completed",
    "Delivered",
    "Cancelled"
]


# CREATE REPAIR
@router.post("/", response_model=RepairResponse, status_code=status.HTTP_201_CREATED)
def create_repair(repair: RepairCreate, db: Session = Depends(get_db)):

    new_repair = Repair(
        customer_name=repair.customer_name,
        customer_phone=repair.customer_phone,
        mobile_brand=repair.mobile_brand,
        mobile_model=repair.mobile_model,
        imei=repair.imei,
        issue_description=repair.issue_description,
        repair_cost=repair.repair_cost
    )

    db.add(new_repair)
    db.commit()
    db.refresh(new_repair)

    return new_repair


# GET ALL REPAIRS
@router.get("/", response_model=list[RepairResponse])
def get_all_repairs(db: Session = Depends(get_db)):

    repairs = db.query(Repair).order_by(
        Repair.repair_id.desc()
    ).all()

    return repairs


# GET REPAIRS BY STATUS
# Keep this route before /{repair_id}
@router.get("/status/{repair_status}", response_model=list[RepairResponse])
def get_repairs_by_status(
    repair_status: str,
    db: Session = Depends(get_db)
):

    if repair_status not in REPAIR_STATUSES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Allowed statuses: {REPAIR_STATUSES}"
        )

    repairs = db.query(Repair).filter(
        Repair.repair_status == repair_status
    ).all()

    return repairs


# GET REPAIR BY ID
@router.get("/{repair_id}", response_model=RepairResponse)
def get_repair_by_id(repair_id: int, db: Session = Depends(get_db)):

    repair = db.query(Repair).filter(
        Repair.repair_id == repair_id
    ).first()

    if not repair:
        raise HTTPException(
            status_code=404,
            detail="Repair record not found"
        )

    return repair


# UPDATE REPAIR
@router.put("/{repair_id}", response_model=RepairResponse)
def update_repair(
    repair_id: int,
    repair_data: RepairUpdate,
    db: Session = Depends(get_db)
):

    repair = db.query(Repair).filter(
        Repair.repair_id == repair_id
    ).first()

    if not repair:
        raise HTTPException(
            status_code=404,
            detail="Repair record not found"
        )

    update_data = repair_data.model_dump(exclude_unset=True)

    # Validate repair status
    if "repair_status" in update_data:
        if update_data["repair_status"] not in REPAIR_STATUSES:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid status. Allowed statuses: {REPAIR_STATUSES}"
            )

        # Automatically set delivery date
        if update_data["repair_status"] == "Delivered":
            if not update_data.get("delivery_date"):
                update_data["delivery_date"] = datetime.now()

    for key, value in update_data.items():
        setattr(repair, key, value)

    db.commit()
    db.refresh(repair)

    return repair


# DELETE REPAIR
@router.delete("/{repair_id}")
def delete_repair(repair_id: int, db: Session = Depends(get_db)):

    repair = db.query(Repair).filter(
        Repair.repair_id == repair_id
    ).first()

    if not repair:
        raise HTTPException(
            status_code=404,
            detail="Repair record not found"
        )

    db.delete(repair)
    db.commit()

    return {
        "message": "Repair record deleted successfully",
        "repair_id": repair_id
    }
