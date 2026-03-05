"""
Pytest tests validating SQL queries against the W3Schools sample SQLite DB.
Tables: Categories, Customers, Employees, OrderDetails, Orders, Products, Shippers, Suppliers
"""
import pytest


# ---------------------------------------------------------------------------
# Schema — Row-count / existence sanity checks
# ---------------------------------------------------------------------------

@pytest.mark.schema
@pytest.mark.smoke
def test_tables_exist(db):
    cur = db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = {row["name"] for row in cur.fetchall()}
    expected = {"Categories", "Customers", "Employees", "OrderDetails", "Orders", "Products", "Shippers", "Suppliers"}
    assert expected.issubset(tables), f"Missing tables: {expected - tables}"


@pytest.mark.schema
def test_row_counts(db):
    expected_counts = {
        "Categories": 8,
        "Customers": 21,
        "Employees": 12,
        "Shippers": 3,
        "Products": 30,
        "Suppliers": 29,
        "Orders": 197,
        "OrderDetails": 670,
    }
    for table, expected in expected_counts.items():
        count = db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        assert count == expected, f"{table}: expected {expected} rows, got {count}"


# ---------------------------------------------------------------------------
# Products
# ---------------------------------------------------------------------------

@pytest.mark.products
@pytest.mark.smoke
def test_no_negative_prices(db):
    rows = db.execute("SELECT ProductName, Price FROM Products WHERE Price < 0").fetchall()
    assert rows == [], f"Products with negative prices: {[dict(r) for r in rows]}"


@pytest.mark.products
def test_products_have_category(db):
    rows = db.execute("SELECT ProductID FROM Products WHERE CategoryID IS NULL").fetchall()
    assert rows == [], "Some products have no CategoryID"


@pytest.mark.products
def test_most_expensive_product(db):
    row = db.execute("SELECT ProductName, Price FROM Products ORDER BY Price DESC LIMIT 1").fetchone()
    assert row is not None
    assert row["Price"] > 0


# ---------------------------------------------------------------------------
# Orders & OrderDetails
# ---------------------------------------------------------------------------

@pytest.mark.orders
@pytest.mark.smoke
def test_all_orders_have_details(db):
    """Every order in Orders must have at least one row in OrderDetails.
    Known data issue: OrderID 10197 has no detail rows in this sample DB.
    """
    orphans = db.execute("""
        SELECT o.OrderID
        FROM Orders o
        LEFT JOIN OrderDetails od ON o.OrderID = od.OrderID
        WHERE od.OrderDetailID IS NULL
    """).fetchall()
    orphan_ids = [r["OrderID"] for r in orphans]
    known_orphans = {10197}   # W3Schools sample DB data gap
    unexpected = set(orphan_ids) - known_orphans
    assert not unexpected, f"Orders with no details (unexpected): {sorted(unexpected)}"


@pytest.mark.orders
def test_order_quantities_positive(db):
    rows = db.execute("SELECT * FROM OrderDetails WHERE Quantity <= 0").fetchall()
    assert rows == [], "OrderDetails rows with zero or negative quantity found"


@pytest.mark.orders
def test_total_revenue(db):
    """Join Products → OrderDetails and compute total revenue; must be > 0."""
    row = db.execute("""
        SELECT ROUND(SUM(od.Quantity * p.Price), 2) AS total_revenue
        FROM OrderDetails od
        JOIN Products p ON od.ProductID = p.ProductID
    """).fetchone()
    assert row["total_revenue"] > 0, "Total revenue should be positive"


@pytest.mark.orders
def test_orders_reference_valid_customers(db):
    orphans = db.execute("""
        SELECT o.OrderID
        FROM Orders o
        LEFT JOIN Customers c ON o.CustomerID = c.CustomerID
        WHERE c.CustomerID IS NULL
    """).fetchall()
    assert orphans == [], f"Orders with invalid CustomerID: {[r['OrderID'] for r in orphans]}"


@pytest.mark.orders
def test_orders_reference_valid_employees(db):
    orphans = db.execute("""
        SELECT o.OrderID
        FROM Orders o
        LEFT JOIN Employees e ON o.EmployeeID = e.EmployeeID
        WHERE e.EmployeeID IS NULL
    """).fetchall()
    assert orphans == [], f"Orders with invalid EmployeeID: {[r['OrderID'] for r in orphans]}"


# ---------------------------------------------------------------------------
# Customers
# ---------------------------------------------------------------------------

@pytest.mark.customers
@pytest.mark.smoke
def test_customers_have_country(db):
    rows = db.execute("SELECT CustomerID FROM Customers WHERE Country IS NULL OR Country = ''").fetchall()
    assert rows == [], "Some customers are missing Country"


@pytest.mark.customers
def test_top_customer_by_orders(db):
    """The customer with the most orders should have placed at least 5."""
    row = db.execute("""
        SELECT CustomerID, COUNT(*) AS order_count
        FROM Orders
        GROUP BY CustomerID
        ORDER BY order_count DESC
        LIMIT 1
    """).fetchone()
    assert row is not None
    assert row["order_count"] >= 5, f"Top customer only has {row['order_count']} orders"


# ---------------------------------------------------------------------------
# Categories & Suppliers
# ---------------------------------------------------------------------------

@pytest.mark.categories
@pytest.mark.smoke
def test_all_categories_have_products(db):
    empty = db.execute("""
        SELECT c.CategoryName
        FROM Categories c
        LEFT JOIN Products p ON c.CategoryID = p.CategoryID
        WHERE p.ProductID IS NULL
    """).fetchall()
    assert empty == [], f"Categories with no products: {[r['CategoryName'] for r in empty]}"


@pytest.mark.categories
def test_suppliers_have_country(db):
    rows = db.execute("SELECT SupplierID FROM Suppliers WHERE Country IS NULL OR Country = ''").fetchall()
    assert rows == [], "Some suppliers are missing Country"