
from pydantic import BaseModel, ConfigDict, Field, EmailStr
from typing import Optional
from datetime import date, datetime
from decimal import Decimal


# ==================================
# 1. PRODUCT SCHEMAS
# ==================================

class ProductCreate(BaseModel):
    product_name: str = Field(min_length=1, max_length=150)
    brand: str = Field(min_length=1, max_length=100)
    model: Optional[str] = None
    category: str
    ram: Optional[str] = None
    storage: Optional[str] = None
    color: Optional[str] = None
    imei: Optional[str] = None
    price: Decimal = Field(gt=0)
    stock_quantity: int = Field(ge=0)
    description: Optional[str] = None


class ProductUpdate(BaseModel):
    product_name: Optional[str] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    category: Optional[str] = None
    ram: Optional[str] = None
    storage: Optional[str] = None
    color: Optional[str] = None
    imei: Optional[str] = None
    price: Optional[Decimal] = Field(default=None, gt=0)
    stock_quantity: Optional[int] = Field(default=None, ge=0)
    description: Optional[str] = None


class ProductResponse(ProductCreate):
    product_id: int

    model_config = ConfigDict(from_attributes=True)


# ==================================
# 2. CUSTOMER SCHEMAS
# ==================================

class CustomerCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str
    address: Optional[str] = None
    city: Optional[str] = None


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None


class CustomerResponse(CustomerCreate):
    customer_id: int
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# ==================================
# 3. SALES SCHEMAS
# ==================================

class SaleCreate(BaseModel):
    invoice_number: Optional[str] = None
    customer_id: Optional[int] = None
    customer_name: str
    product_id: int
    quantity: int = Field(gt=0)
    unit_price: Optional[Decimal] = Field(default=None, gt=0)
    discount: Decimal = Field(default=Decimal("0"), ge=0)
    payment_method: str


class SaleResponse(BaseModel):
    sale_id: int
    invoice_number: str
    customer_id: Optional[int]
    customer_name: str
    product_id: int
    product_name: str
    imei: Optional[str]
    quantity: int
    unit_price: Decimal
    discount: Decimal
    gst_amount: Decimal
    total_amount: Decimal
    payment_method: str
    sale_date: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


# ==================================
# 4. REPAIR SCHEMAS
# ==================================

class RepairCreate(BaseModel):
    customer_name: str
    customer_phone: str
    mobile_brand: str
    mobile_model: str
    imei: str
    issue_description: str
    repair_cost: Decimal = Field(default=Decimal("0"), ge=0)


class RepairUpdate(BaseModel):
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    mobile_brand: Optional[str] = None
    mobile_model: Optional[str] = None
    imei: Optional[str] = None
    issue_description: Optional[str] = None
    repair_cost: Optional[Decimal] = Field(default=None, ge=0)
    repair_status: Optional[str] = None
    delivery_date: Optional[datetime] = None


class RepairResponse(RepairCreate):
    repair_id: int
    repair_status: str
    received_date: Optional[datetime]
    delivery_date: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


# ==================================
# 5. WARRANTY SCHEMAS
# ==================================

class WarrantyCreate(BaseModel):
    product_id: int
    product_name: str
    imei: Optional[str] = None
    customer_name: str
    customer_phone: str
    purchase_date: date
    expiry_date: date
    warranty_period: int = Field(gt=0)


class WarrantyUpdate(BaseModel):
    product_id: Optional[int] = None
    product_name: Optional[str] = None
    imei: Optional[str] = None
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    purchase_date: Optional[date] = None
    expiry_date: Optional[date] = None
    warranty_period: Optional[int] = Field(default=None, gt=0)
    warranty_status: Optional[str] = None


class WarrantyResponse(WarrantyCreate):
    warranty_id: int
    warranty_status: str

    model_config = ConfigDict(from_attributes=True)
