import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from main import app
from database import Base, get_db
from models.product import Product
from models.category import Category
from unittest.mock import Mock


# Create a separate in-memory database for tests
SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={
        "check_same_thread": False,
        "autocommit": False,
    },
    poolclass=StaticPool,
)


@pytest.fixture(scope="session", autouse=True)
def create_test_tables():
    Base.metadata.create_all(bind=engine)

    yield

    Base.metadata.drop_all(bind=engine)


@pytest.fixture(autouse=True)
def db_session():
    connection = engine.connect()
    transaction = connection.begin()

    db = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
    )

    original_overrides = app.dependency_overrides.copy()

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    yield db

    app.dependency_overrides.clear()
    app.dependency_overrides.update(original_overrides)

    db.close()
    transaction.rollback()
    connection.close()
@pytest.fixture
def category(db_session):
    category = Category(name="Electronics")

    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)

    return category


client = TestClient(app)

def test_get_products():
    response = client.get("/products/")

    assert response.status_code == 200
    assert response.json() == []
    
def test_create_product(category):
    new_product = {
        "name": "Tablet",
        "price": 500,
        "stock": 10,
        "category_id": category.id
    }

    response = client.post("/products/", json=new_product)

    assert response.status_code == 201

    data = response.json()

    assert data["id"] is not None
    assert data["name"] == "Tablet"
    assert data["price"] == 500
    assert data["stock"] == 10
    assert data["category_id"] == category.id
    

def test_create_duplicate_product(category):
    first_product = {
        "name": "Laptop",
        "price": 1200,
        "stock": 4,
        "category_id": category.id
    }

    second_product = {
        "name": "Laptop",
        "price": 2340,
        "stock": 50,
        "category_id": category.id
    }

    first_response = client.post("/products/", json=first_product)
    second_response = client.post("/products/", json=second_product)

    assert first_response.status_code == 201
    assert second_response.status_code == 201

    assert first_response.json()["id"] != second_response.json()["id"]
    
def test_get_product_by_id(category):
    new_product = {
        "name": "Keyboard",
        "price": 80,
        "stock": 15,
        "category_id": category.id
    }

    create_response = client.post("/products/", json=new_product)
    assert create_response.status_code == 201

    product_id = create_response.json()["id"]

    response = client.get(f"/products/{product_id}")

    assert response.status_code == 200
    
def test_get_nonexistent_product():
    response = client.get("/products/99999")

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()  
    
def test_update_product(category):
    new_product = {
        "name": "Monitor",
        "price": 300,
        "stock": 8,
        "category_id": category.id
    }

    create_response = client.post("/products/", json=new_product)
    product_id = create_response.json()["id"]

    update_response = client.patch(
        f"/products/{product_id}",
        json={"price": 450}
    )

    assert update_response.status_code == 200

    data = update_response.json()

    assert data["id"] == product_id
    assert data["price"] == 450
    assert data["stock"] == 8
    assert data["category_id"] == category.id
def test_update_product_with_empty_body(db_session, category):
    product = Product(
        name="Test Product",
        price=100,
        stock=10,
        category_id=category.id
    )

    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)

    product_id = product.id

    response = client.patch(
        f"/products/{product_id}",
        json={}
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "At least one field must be provided"
def test_delete_product(category):
    new_product = {
        "name": "Mouse",
        "price": 25,
        "stock": 20,
        "category_id": category.id
    }

    create_response = client.post("/products/", json=new_product)
    product_id = create_response.json()["id"]

    delete_response = client.delete(f"/products/{product_id}")

    assert delete_response.status_code == 204
    assert delete_response.content == b""

    get_response = client.get(f"/products/{product_id}")

    assert get_response.status_code == 404    
    
def test_create_product_with_negative_price(category):
    new_product = {
        "name": "Invalid Product",
        "price": -100,
        "stock": 5,
        "category_id": category.id
    }

    response = client.post("/products/", json=new_product)

    assert response.status_code == 422  
    
def test_update_nonexistent_product():
    response = client.patch(
        "/products/99999",
        json={"price": 100}
    )

    assert response.status_code == 404
    
def test_create_product_with_nonexistent_category():
    new_product = {
        "name": "Tablet",
        "price": 500,
        "stock": 10,
        "category_id": 99999
    }

    response = client.post("/products/", json=new_product)

    assert response.status_code == 404
def test_delete_nonexistent_product():
    response = client.delete("/products/99999")

    assert response.status_code == 404
    
def test_change_stock(category):
    new_product = {
        "name": "Cellphone",
        "price": 300,
        "stock": 8,
        "category_id": category.id
    }  
    
    create_response = client.post("/products/", json=new_product)
    product_id = create_response.json()["id"]
    
    update_response = client.patch(
        f"/products/{product_id}",
        json={"stock": 25}
    )     
    
    assert update_response.status_code == 200     
    
    data = update_response.json()
    
    assert data["id"] == product_id
    assert data["price"] == 300
    assert data["stock"] == 25    
    
def test_get_products_pagination():
    response = client.get("/products/?skip=0&limit=1")

    assert response.status_code == 200
    assert len(response.json()) <= 1
    
def test_get_products_invalid_skip():
    response = client.get("/products/?skip=-1&limit=5")

    assert response.status_code == 422     
    
def test_get_products_pagination_limit(category):
    products = [
        {"name": "Product A", "price": 100, "stock": 10, "category_id": category.id},
        {"name": "Product B", "price": 200, "stock": 20, "category_id": category.id},
        {"name": "Product C", "price": 300, "stock": 30, "category_id": category.id},
        {"name": "Product D", "price": 400, "stock": 40, "category_id": category.id},
    ]

    for product in products:
        client.post("/products/", json=product)

    response = client.get("/products/?skip=0&limit=3")

    assert response.status_code == 200

    result = response.json()

    assert len(result) == 3

    ids = [product["id"] for product in result]
    assert ids == sorted(ids)
    
@pytest.mark.parametrize(
    "query",
    [
        "skip=-1",
        "limit=0",
        "limit=101",
    ],
)
    
def test_invalid_pagination_params(query):
    response = client.get(f"/products/?{query}")

    assert response.status_code == 422  
    

@pytest.mark.parametrize(
    "skip,limit,expected_count",
    [
        (0, 1, 1),
        (0, 10, 6),
        (0, 100, 6),
        (5, 10, 1),
    ],
)
def test_get_products_valid_pagination(skip, limit, expected_count, category):
    products = [
        {"name": "Product A", "price": 100, "stock": 10, "category_id": category.id},
        {"name": "Product B", "price": 200, "stock": 20, "category_id": category.id},
        {"name": "Product C", "price": 300, "stock": 30, "category_id": category.id},
        {"name": "Product D", "price": 400, "stock": 40, "category_id": category.id},
        {"name": "Product E", "price": 500, "stock": 50, "category_id": category.id},
        {"name": "Product F", "price": 600, "stock": 60, "category_id": category.id},
    ]

    for product in products:
        client.post("/products/", json=product)

    response = client.get(
        f"/products/?skip={skip}&limit={limit}"
    )

    assert response.status_code == 200
    assert len(response.json()) == expected_count
    
    
def test_get_products_pagination_order(category):
    products = [
        {"name": "Product A", "price": 100, "stock": 10, "category_id": category.id},
        {"name": "Product B", "price": 200, "stock": 20, "category_id": category.id},
        {"name": "Product C", "price": 300, "stock": 30, "category_id": category.id},
        {"name": "Product D", "price": 400, "stock": 40, "category_id": category.id},
        {"name": "Product E", "price": 500, "stock": 50, "category_id": category.id},
        {"name": "Product F", "price": 600, "stock": 60, "category_id": category.id},
    ]   

    
    for product in products:
        client.post("/products/", json=product)
    
    response = client.get(
        f"/products/?skip=2&limit=3"
    )
    
    names = [product["name"] for product in response.json()]
    
    assert response.status_code == 200
    assert names == ["Product C", "Product D", "Product E"]
    
@pytest.mark.parametrize(
    "skip",
    [
        6,
        8,
    ],
)

def test_get_products_pagination_out_of_range(skip):
    products = [
        {"name": "Product A", "price": 100, "stock": 10},
        {"name": "Product B", "price": 200, "stock": 20},
        {"name": "Product C", "price": 300, "stock": 30},
        {"name": "Product D", "price": 400, "stock": 40},
        {"name": "Product E", "price": 500, "stock": 50},
        {"name": "Product F", "price": 600, "stock": 60},
    ]   
    for product in products:
            client.post("/products/", json=product)
        
    response = client.get(
        f"/products/?skip={skip}&limit=10"
    )
    
    assert response.status_code == 200
    assert response.json() == []
    
@pytest.mark.parametrize(
    "query, expected_location",
    [
        ("skip=abc", ["query", "skip"]),
        ("limit=abc", ["query", "limit"]),
    ],
)
def test_invalid_pagination_non_numeric(query, expected_location):
    response = client.get(f"/products/?{query}")

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == expected_location
    # print(response.json())
    
def test_get_products_response_structure(category):
    product = {
        "name": "Test Product",
        "price": 100,
        "stock": 10,
        "category_id": category.id
    }

    create_response = client.post("/products/", json=product)
    assert create_response.status_code == 201

    response = client.get("/products/")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) == 1
    assert isinstance(data[0], dict)

    assert isinstance(data[0]["name"], str)
    assert isinstance(data[0]["price"], (int, float))
    assert isinstance(data[0]["stock"], int)
    assert isinstance(data[0]["category_id"], int)
    
def test_update_product_with_negative_price(category):
    new_product = {
        "name": "Tablet",
        "price": 300,
        "stock": 8,
        "category_id": category.id
    }
     
    response = client.post("/products/", json=new_product)
    
    data = response.json()
    
    assert response.status_code == 201
     
    update_response = client.patch(
        f"/products/{data["id"]}",
        json={"price": -100}
    )
    
    assert update_response.status_code == 422
    
    get_response = client.get(f"/products/{data["id"]}")
    
    assert get_response.status_code == 200
    
    data = get_response.json()
    
    assert data["price"] == 300
    assert data["stock"] == 8  
    assert data["category_id"] == category.id
    

def test_check_new_product(category):
    new_product = {
        "name": "Test Isolation",
        "price": 300,
        "stock": 8,
        "category_id": category.id
    }

    # Create a new product
    create_response = client.post(
        "/products/",
        json=new_product
    )

    data = create_response.json()

    # Check response
    assert create_response.status_code == 201
    assert data["name"] == "Test Isolation"
    assert data["price"] == 300
    assert data["stock"] == 8
    assert data["category_id"] == category.id

    # Retrieve products from database through API
    get_response = client.get("/products/")

    products = get_response.json()

    # Check that the new product exists
    assert any(
        product["name"] == "Test Isolation"
        for product in products
    )
def test_get_products_with_mock_db():
    fake_db = Mock()
    fake_db.scalars.return_value.all.return_value = []

    def override_get_db():
        yield fake_db

    app.dependency_overrides[get_db] = override_get_db

    response = client.get("/products/")

    assert response.status_code == 200
    assert response.json() == []

    fake_db.scalars.assert_called_once()

    

 
    
    
      
    
               
         
      

