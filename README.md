# Mobile Shop Management System API

A learning-focused REST API for managing a mobile shop's products, customers, sales, repairs, and warranties. The backend is built with Python and FastAPI, uses SQLAlchemy to access MySQL, and validates request and response data with Pydantic.

## Features

- CRUD operations for products, customers, repairs, and warranties.
- Product search, category filtering, and low-stock lookup.
- Customer search by name, email, or phone.
- Sales with generated invoice numbers, product-price lookup, 18% GST, discounts, and stock updates.
- Repair status tracking, including automatic delivery-date assignment when marked Delivered.
- Warranty status and purchase/expiry-date validation.
- Interactive API documentation provided by FastAPI.

## Technology stack

- Python
- FastAPI
- SQLAlchemy
- MySQL with `mysql-connector-python`
- Pydantic
- Uvicorn

## Project structure

```text
.
├── main.py
├── database.py
├── dependencies.py
├── models.py
├── schemas.py
├── requriments.txt
└── routers/
    ├── customers.py
    ├── products.py
    ├── repairs.py
    ├── sales.py
    └── warranties.py
```

The project defines five independent tables: `products`, `customers`, `sales`, `repairs`, and `warranties`. IDs such as `product_id` and `customer_id` stored in sales or warranty records are integer values; the models do not define foreign-key or ORM relationships.

## Setup

### 1. Create and activate a virtual environment

```bash
python -m venv .venv
```

Activate it on macOS/Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

The dependency file in this repository is named `requriments.txt`:

```bash
pip install -r requriments.txt
```

### 3. Create a MySQL database

Create the database before starting the API:

```sql
CREATE DATABASE mobile_shop_db;
```

Configure the MySQL username, password, host, port, and database name in `database.py`. The connection URL is built with SQLAlchemy's `URL.create()`.

### 4. Start the API

Run this command from the project directory:

```bash
uvicorn main:app --reload
```

The application creates missing tables from the SQLAlchemy models when it starts. This does not migrate or alter existing table schemas.

## API documentation

With the server running, open:

- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>
- Health/welcome endpoint: <http://127.0.0.1:8000/>

All endpoints use the local base URL `http://127.0.0.1:8000` unless configured otherwise.

## Endpoints

### Products

| Method | Path | Description |
| --- | --- | --- |
| POST | `/products/` | Create a product |
| GET | `/products/` | List products |
| GET | `/products/{product_id}` | Get a product |
| PUT | `/products/{product_id}` | Update a product |
| DELETE | `/products/{product_id}` | Delete a product |
| GET | `/products/search/?keyword={keyword}` | Search product name, brand, or model |
| GET | `/products/low-stock/?threshold=5` | List products at or below the stock threshold |
| GET | `/products/category/{category}` | Filter products by category |

### Customers

| Method | Path | Description |
| --- | --- | --- |
| POST | `/customers/` | Create a customer |
| GET | `/customers/` | List customers |
| GET | `/customers/{customer_id}` | Get a customer |
| PUT | `/customers/{customer_id}` | Update a customer |
| DELETE | `/customers/{customer_id}` | Delete a customer |
| GET | `/customers/search/?keyword={keyword}` | Search customer name, email, or phone |

### Sales

| Method | Path | Description |
| --- | --- | --- |
| POST | `/sales/` | Create a sale |
| GET | `/sales/` | List sales |
| GET | `/sales/{sale_id}` | Get a sale |
| GET | `/sales/invoice/{invoice_number}` | List sale lines for an invoice |
| DELETE | `/sales/{sale_id}` | Delete a sale and restore its product stock |

A sale represents one product line. The API looks up the current product price, applies the requested fixed discount to the subtotal, calculates 18% GST on the discounted amount, generates an invoice number, and reduces stock. An optional customer ID must identify an existing customer. An IMEI-tracked product can only be sold one at a time.

### Repairs

| Method | Path | Description |
| --- | --- | --- |
| POST | `/repairs/` | Register a repair |
| GET | `/repairs/` | List repairs |
| GET | `/repairs/{repair_id}` | Get a repair |
| GET | `/repairs/status/{repair_status}` | Filter repairs by status |
| PUT | `/repairs/{repair_id}` | Update a repair |
| DELETE | `/repairs/{repair_id}` | Delete a repair |

Allowed repair statuses: `Received`, `Under Inspection`, `In Progress`, `Completed`, `Delivered`, and `Cancelled`. Updating a repair to `Delivered` sets the delivery date if one was not supplied.

### Warranties

| Method | Path | Description |
| --- | --- | --- |
| POST | `/warranties/` | Register a warranty |
| GET | `/warranties/` | List warranties |
| GET | `/warranties/{warranty_id}` | Get a warranty |
| GET | `/warranties/status/{warranty_status}` | Filter warranties by status |
| PUT | `/warranties/{warranty_id}` | Update a warranty |
| DELETE | `/warranties/{warranty_id}` | Delete a warranty |

Allowed warranty statuses: `Active`, `Expired`, `Claimed`, and `Cancelled`. The expiry date must be after the purchase date. When a warranty is updated and its expiry date is in the past, an `Active` status is changed to `Expired`.

## Data and validation notes

- Product IMEIs and customer email addresses must be unique when supplied/created.
- Sales reject quantities exceeding available stock and discounts greater than the sale subtotal.
- Repair and warranty status values are checked against the allowed values above.
- FastAPI returns request validation errors as HTTP 422 responses. Not-found records generally return HTTP 404; invalid business rules generally return HTTP 400.

## Security

This project does not implement login, authentication, or authorization. It is intended for local learning and should not be exposed as a production service without appropriate security controls. Configure database credentials for your own environment, keep secrets out of source control, and rotate any credentials that may have been exposed.
