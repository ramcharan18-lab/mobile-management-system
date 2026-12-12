
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, DECIMAL
from sqlalchemy.sql import func
from database import Base


# ==================================
# 1. PRODUCTS TABLE
# ==================================

class Product(Base):
    __tablename__ = "products"

    product_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    product_name = Column(String(150), nullable=False)
    brand = Column(String(100), nullable=False)
    model = Column(String(100))
    category = Column(String(50), nullable=False)
    ram = Column(String(20), nullable=True)
    storage = Column(String(20), nullable=True)
    color = Column(String(50))
    imei = Column(String(20), unique=True, nullable=True)
    price = Column(DECIMAL(10, 2), nullable=False)
    stock_quantity = Column(Integer, default=0, nullable=False)
    description = Column(Text)


# ==================================
# 2. CUSTOMERS TABLE
# ==================================

class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    phone = Column(String(15), nullable=False)
    address = Column(String(255))
    city = Column(String(100))
    created_at = Column(DateTime, server_default=func.now())


# ==================================
# 3. SALES TABLE
# ==================================

class Sale(Base):
    __tablename__ = "sales"

    sale_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    invoice_number = Column(String(50), nullable=False)
    customer_id = Column(Integer, nullable=True)
    customer_name = Column(String(100), nullable=False)
    product_id = Column(Integer, nullable=False)
    product_name = Column(String(150), nullable=False)
    imei = Column(String(20), nullable=True)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(DECIMAL(10, 2), nullable=False)
    discount = Column(DECIMAL(10, 2), default=0)
    gst_amount = Column(DECIMAL(10, 2), default=0)
    total_amount = Column(DECIMAL(10, 2), nullable=False)
    payment_method = Column(String(50), nullable=False)
    sale_date = Column(DateTime, server_default=func.now())


# ==================================
# 4. REPAIRS TABLE
# ==================================

class Repair(Base):
    __tablename__ = "repairs"

    repair_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    customer_name = Column(String(100), nullable=False)
    customer_phone = Column(String(15), nullable=False)
    mobile_brand = Column(String(100), nullable=False)
    mobile_model = Column(String(100), nullable=False)
    imei = Column(String(20), nullable=False)
    issue_description = Column(Text, nullable=False)
    repair_cost = Column(DECIMAL(10, 2), default=0)
    repair_status = Column(String(50), default="Received")
    received_date = Column(DateTime, server_default=func.now())
    delivery_date = Column(DateTime, nullable=True)


# ==================================
# 5. WARRANTIES TABLE
# ==================================

class Warranty(Base):
    __tablename__ = "warranties"

    warranty_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    product_id = Column(Integer, nullable=False)
    product_name = Column(String(150), nullable=False)
    imei = Column(String(20), nullable=True)
    customer_name = Column(String(100), nullable=False)
    customer_phone = Column(String(15), nullable=False)
    purchase_date = Column(Date, nullable=False)
    expiry_date = Column(Date, nullable=False)
    warranty_status = Column(String(50), default="Active")
    warranty_period = Column(Integer, nullable=False)
