from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from database import Base, engine
from models.product import Product  
from models.category import Category
from models.tag import Tag
from models.user import User
from models.product_tag import ProductTag
from routers.products import router as products_router
from routers.customers import router as customers_router
from routers.transactions import router as transactions_router
from routers.auth import router as auth_router
import httpx

app = FastAPI(
    title="Store Report API",
    description="A practice project for learning FastAPI",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)

Base.metadata.create_all(bind=engine)

app.include_router(products_router)
app.include_router(customers_router)
app.include_router(transactions_router)
app.include_router(auth_router)

url = "https://jsonplaceholder.typicode.com/users/1"


async def fetch_user():
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url)
            response.raise_for_status()

        return response.json()

    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="External API timed out")

    except httpx.HTTPStatusError:
        raise HTTPException(status_code=502, detail="External API returned an error")

    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Could not connect to external API")


@app.get("/")
async def root():
    return {"message": "Store Report API is running. Go to /docs"}


@app.get("/external-users/1")
async def get_external_user():
    user = await fetch_user()
    return user

def send_sms(phone_number:str):
    print(f"Sending SMS to {phone_number}")


@app.post("/orders")
async def create_order(background_tasks: BackgroundTasks):
    background_tasks.add_task(send_sms, "09123456789")
    return {"message": "Order created successfully"}
