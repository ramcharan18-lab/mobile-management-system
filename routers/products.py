
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from dependencies import get_db
from models import Product
from schemas import ProductCreate, ProductUpdate, ProductResponse


router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


# ==================================
# 1. ADD PRODUCT
# POST /products/
# ==================================

@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def add_product(product: ProductCreate, db: Session = Depends(get_db)):

    if product.imei:
        existing_product = db.query(Product).filter(
            Product.imei == product.imei
        ).first()

        if existing_product:
            raise HTTPException(
                status_code=400,
                detail="This IMEI number already exists"
            )

    new_product = Product(**product.model_dump())

    try:
        db.add(new_product)
        db.commit()
        db.refresh(new_product)
        return new_product

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Product could not be added. Check duplicate values."
        )


# ==================================
# 2. GET ALL PRODUCTS
# GET /products/
# ==================================

@router.get("/", response_model=list[ProductResponse])
def get_all_products(db: Session = Depends(get_db)):

    products = db.query(Product).all()

    return products


# ==================================
# 3. SEARCH PRODUCTS
# GET /products/search/
# ==================================

@router.get("/search/", response_model=list[ProductResponse])
def search_products(
    keyword: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):

    products = db.query(Product).filter(
        (Product.product_name.ilike(f"%{keyword}%")) |
        (Product.brand.ilike(f"%{keyword}%")) |
        (Product.model.ilike(f"%{keyword}%"))
    ).all()

    return products


# ==================================
# 4. GET LOW STOCK PRODUCTS
# GET /products/low-stock/
# ==================================

@router.get("/low-stock/", response_model=list[ProductResponse])
def get_low_stock_products(
    threshold: int = Query(default=5, ge=0),
    db: Session = Depends(get_db)
):

    products = db.query(Product).filter(
        Product.stock_quantity <= threshold
    ).all()

    return products


# ==================================
# 5. FILTER PRODUCTS BY CATEGORY
# GET /products/category/{category}
# ==================================

@router.get("/category/{category}", response_model=list[ProductResponse])
def get_products_by_category(
    category: str,
    db: Session = Depends(get_db)
):

    products = db.query(Product).filter(
        Product.category.ilike(category)
    ).all()

    return products


# ==================================
# 6. GET PRODUCT BY ID
# GET /products/{product_id}
# ==================================

@router.get("/{product_id}", response_model=ProductResponse)
def get_product_by_id(
    product_id: int,
    db: Session = Depends(get_db)
):

    product = db.query(Product).filter(
        Product.product_id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product


# ==================================
# 7. UPDATE PRODUCT
# PUT /products/{product_id}
# ==================================

@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: Session = Depends(get_db)
):

    product = db.query(Product).filter(
        Product.product_id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    update_data = product_data.model_dump(exclude_unset=True)

    if "imei" in update_data and update_data["imei"]:
        existing_product = db.query(Product).filter(
            Product.imei == update_data["imei"],
            Product.product_id != product_id
        ).first()

        if existing_product:
            raise HTTPException(
                status_code=400,
                detail="This IMEI number already exists"
            )

    for key, value in update_data.items():
        setattr(product, key, value)

    try:
        db.commit()
        db.refresh(product)
        return product

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Product could not be updated. Check duplicate values."
        )


# ==================================
# 8. DELETE PRODUCT
# DELETE /products/{product_id}
# ==================================

@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
):

    product = db.query(Product).filter(
        Product.product_id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    db.delete(product)
    db.commit()

    return {
        "message": "Product deleted successfully",
        "product_id": product_id
    }
