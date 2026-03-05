# SQL Pytest — W3Schools SQLite DB Test Suite

Pytest-based data quality tests for the [W3Schools sample database](https://www.w3schools.com/sql/trysql.asp?filename=trysql_select_all) stored as a local SQLite file.

---

## Project Structure

```
SQL_pytest/
├── conftest.py          # Shared pytest fixtures (DB connection)
├── test_queries.py      # All test functions with pytest markers
├── run_tests.py         # CLI runner — run by suite, marker, or test name
├── pytest.ini           # Registered markers and test paths
├── requirements.txt     # Pinned dependencies
├── venv/                # Virtual environment (not committed)
└── README.md
```

---

## Database

| Property | Value |
|---|---|
| Engine | SQLite 3 |
| File | `C:\Users\hagai\Downloads\w3schools_sample_full.db` |
| Tables | Categories, Customers, Employees, OrderDetails, Orders, Products, Shippers, Suppliers |

### Schema Overview

| Table | Rows | Key Columns |
|---|---|---|
| Categories | 8 | CategoryID, CategoryName, Description |
| Customers | 21 | CustomerID, CustomerName, City, Country |
| Employees | 12 | EmployeeID, FirstName, LastName, BirthDate |
| Shippers | 3 | ShipperID, ShipperName, Phone |
| Suppliers | 29 | SupplierID, SupplierName, Country |
| Products | 30 | ProductID, ProductName, CategoryID, SupplierID, Price |
| Orders | 197 | OrderID, CustomerID, EmployeeID, OrderDate, ShipperID |
| OrderDetails | 670 | OrderDetailID, OrderID, ProductID, Quantity |

---

## Setup

### 1. Create and activate virtual environment

```bash
# Create
python -m venv venv

# Activate — Windows PowerShell
venv\Scripts\Activate.ps1

# Activate — Git Bash / bash
source venv/Scripts/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

---

## Markers

Markers are registered in [pytest.ini](pytest.ini) and applied directly in [test_queries.py](test_queries.py).

| Marker | Description | Tests |
|---|---|---|
| `smoke` | Fast sanity check — one test per suite | 5 |
| `schema` | Table existence and row-count checks | 2 |
| `products` | Product data quality checks | 3 |
| `orders` | Orders and OrderDetails integrity checks | 5 |
| `customers` | Customer data quality checks | 2 |
| `categories` | Category and supplier checks | 2 |

> Tests can carry multiple markers. All smoke tests also carry their suite marker (e.g. `test_tables_exist` has both `@pytest.mark.schema` and `@pytest.mark.smoke`).

---

## Running Tests

### Run everything

```bash
# pytest directly
pytest -v

# via runner
python run_tests.py -v
```

### Run the smoke suite (fast sanity check — 5 tests)

```bash
# pytest directly
pytest -m smoke -v

# via runner
python run_tests.py --smoke -v
```

### Run a named suite (by marker)

```bash
# pytest directly
pytest -m schema -v
pytest -m products -v
pytest -m orders -v
pytest -m customers -v
pytest -m categories -v

# via runner
python run_tests.py --suite schema
python run_tests.py --suite products
python run_tests.py --suite orders
python run_tests.py --suite customers
python run_tests.py --suite categories
```

### Run multiple suites at once

```bash
# pytest directly — combine with 'or'
pytest -m "products or orders" -v

# via runner — space-separated
python run_tests.py --suite products orders -v
```

### Exclude a marker

```bash
pytest -m "not smoke" -v
```

### Run a single test by name

```bash
# pytest directly
pytest test_queries.py::test_tables_exist -v

# via runner
python run_tests.py --test test_tables_exist -v
```

### Run multiple individual tests

```bash
python run_tests.py --test test_row_counts test_total_revenue -v
```

### List all suites, markers, and smoke tests

```bash
python run_tests.py --list
```

### Pass extra pytest flags

Any unrecognised flags are forwarded directly to pytest:

```bash
python run_tests.py --suite orders --tb=short   # short traceback
python run_tests.py --smoke -x                  # stop on first failure
python run_tests.py -v --no-header
```

---

## Test Suites

### `schema` — Structure & Row Counts

| Test | Markers | What it checks |
|---|---|---|
| `test_tables_exist` | `schema` `smoke` | All 8 expected tables are present in the DB |
| `test_row_counts` | `schema` | Each table has the exact expected number of rows |

### `products` — Product Data Quality

| Test | Markers | What it checks |
|---|---|---|
| `test_no_negative_prices` | `products` `smoke` | No product has a negative price |
| `test_products_have_category` | `products` | Every product has a non-NULL CategoryID |
| `test_most_expensive_product` | `products` | The top-priced product exists and has price > 0 |

### `orders` — Orders & Order Details Integrity

| Test | Markers | What it checks |
|---|---|---|
| `test_all_orders_have_details` | `orders` `smoke` | Every order has ≥1 row in OrderDetails *(see Known Data Issues)* |
| `test_order_quantities_positive` | `orders` | No OrderDetails row has Quantity ≤ 0 |
| `test_total_revenue` | `orders` | SUM(Quantity × Price) across all orders is > 0 |
| `test_orders_reference_valid_customers` | `orders` | All Orders.CustomerID values exist in Customers |
| `test_orders_reference_valid_employees` | `orders` | All Orders.EmployeeID values exist in Employees |

### `customers` — Customer Data Quality

| Test | Markers | What it checks |
|---|---|---|
| `test_customers_have_country` | `customers` `smoke` | No customer has a NULL or empty Country |
| `test_top_customer_by_orders` | `customers` | The busiest customer placed at least 5 orders |

### `categories` — Categories & Suppliers

| Test | Markers | What it checks |
|---|---|---|
| `test_all_categories_have_products` | `categories` `smoke` | Every category has at least one product assigned |
| `test_suppliers_have_country` | `categories` | No supplier has a NULL or empty Country |

---

## Known Data Issues

| Issue | Detail |
|---|---|
| Orphan order | `OrderID 10197` exists in the `Orders` table but has no rows in `OrderDetails`. This is a gap in the W3Schools sample data, not a test bug. The test documents and allows this specific case. |

---

## Extending the Suite

### 1. Add the test to [test_queries.py](test_queries.py)

Decorate with the appropriate suite marker. Add `@pytest.mark.smoke` if it should be the first/representative test for a new suite.

```python
import pytest

@pytest.mark.employees
@pytest.mark.smoke
def test_employees_have_birthdate(db):
    rows = db.execute("SELECT EmployeeID FROM Employees WHERE BirthDate IS NULL").fetchall()
    assert rows == [], "Some employees are missing BirthDate"
```

### 2. Register the marker in [pytest.ini](pytest.ini)

```ini
markers =
    ...
    employees: Employee data quality checks
```

### 3. Register the suite in [run_tests.py](run_tests.py)

```python
SUITES = {
    ...
    "employees": [
        "test_employees_have_birthdate",
    ],
}
```

---

## Dependencies

| Package | Version | Purpose |
|---|---|---|
| pytest | 9.0.2 | Test framework |
| colorama | 0.4.6 | Coloured terminal output (Windows) |
| pluggy | 1.6.0 | pytest plugin system |
| packaging | 26.0 | pytest dependency |
| iniconfig | 2.3.0 | pytest config parsing |
