
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from decimal import Decimal, ROUND_HALF_UP
from uuid import uuid4
from datetime import datetime

from dependencies import get_db
from models import Sale, Product, Customer
from schemas import SaleCreate, SaleResponse

router = APIRouter(
    prefix="/sales",
    tags=["Sales"]
)

# GST rate: 18%
GST_RATE = Decimal("0.18")


# CREATE SALE
@router.post("/", response_model=SaleResponse, status_code=status.HTTP_201_CREATED)
def create_sale(sale: SaleCreate, db: Session = Depends(get_db)):

    # Check whether product exists
    product = db.query(Product).filter(
        Product.product_id == sale.product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    # Check customer if customer_id is provided
    if sale.customer_id is not None:
        customer = db.query(Customer).filter(
            Customer.customer_id == sale.customer_id
        ).first()

        if not customer:
            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

    # Check available stock
    if product.stock_quantity < sale.quantity:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient stock. Available stock: {product.stock_quantity}"
        )

    # An IMEI-tracked mobile represents one physical device
    if product.imei and sale.quantity != 1:
        raise HTTPException(
            status_code=400,
            detail="IMEI-tracked mobile phones can only be sold one at a time"
        )

    # Get actual product price from database
    unit_price = Decimal(str(product.price))

    # Calculate subtotal
    subtotal = unit_price * sale.quantity

    # Check discount
    discount = Decimal(str(sale.discount))

    if discount > subtotal:
        raise HTTPException(
            status_code=400,
            detail="Discount cannot be greater than the subtotal"
        )

    # Calculate taxable amount
    taxable_amount = subtotal - discount

    # Calculate GST
    gst_amount = (taxable_amount * GST_RATE).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

    # Calculate final amount
    total_amount = taxable_amount + gst_amount

    # Generate invoice number
    invoice_number = (
        f"INV-{datetime.now().strftime('%Y%m%d')}-{uuid4().hex[:6].upper()}"
    )

    # Create sale record
    new_sale = Sale(
        invoice_number=invoice_number,
        customer_id=sale.customer_id,
        customer_name=sale.customer_name,
        product_id=product.product_id,
        product_name=product.product_name,
        imei=product.imei,
        quantity=sale.quantity,
        unit_price=unit_price,
        discount=discount,
        gst_amount=gst_amount,
        total_amount=total_amount,
        payment_method=sale.payment_method
    )

    # Reduce product stock
    product.stock_quantity -= sale.quantity

    db.add(new_sale)
    db.commit()
    db.refresh(new_sale)

    return new_sale


# GET ALL SALES
@router.get("/", response_model=list[SaleResponse])
def get_all_sales(db: Session = Depends(get_db)):

    sales = db.query(Sale).order_by(
        Sale.sale_id.desc()
    ).all()

    return sales


# GET SALES BY INVOICE NUMBER
@router.get("/invoice/{invoice_number}", response_model=list[SaleResponse])
def get_sales_by_invoice(
    invoice_number: str,
    db: Session = Depends(get_db)
):

    sales = db.query(Sale).filter(
        Sale.invoice_number == invoice_number
    ).all()

    if not sales:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    return sales


# GET SALE BY ID
@router.get("/{sale_id}", response_model=SaleResponse)
def get_sale_by_id(sale_id: int, db: Session = Depends(get_db)):

    sale = db.query(Sale).filter(
        Sale.sale_id == sale_id
    ).first()

    if not sale:
        raise HTTPException(
            status_code=404,
            detail="Sale not found"
        )

    return sale


# DELETE SALE AND RESTORE STOCK
@router.delete("/{sale_id}")
def delete_sale(sale_id: int, db: Session = Depends(get_db)):

    sale = db.query(Sale).filter(
        Sale.sale_id == sale_id
    ).first()

    if not sale:
        raise HTTPException(
            status_code=404,
            detail="Sale not found"
        )

    # Find the original product
    product = db.query(Product).filter(
        Product.product_id == sale.product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Original product not found. Sale was not deleted."
        )

    # Restore the stock quantity
    product.stock_quantity += sale.quantity

    db.delete(sale)
    db.commit()

    return {
        "message": "Sale deleted successfully and product stock restored",
        "sale_id": sale_id,
        "restored_quantity": sale.quantity
    }
