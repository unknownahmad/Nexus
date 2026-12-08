from contextlib import asynccontextmanager
import os
import secrets

from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security.api_key import APIKeyHeader

load_dotenv()

from app.repositories.database import engine
from app.repositories.models import user_orm
from app.api.routers import user_router, weather_router, resource_router, booking_router, review_router, maintenance_router


def validate_config() -> None:
    if not os.getenv("DATABASE_URL", "").strip():
        raise RuntimeError("Missing required environment variable: DATABASE_URL")
    if not os.getenv("ADMIN_API_KEY", "").strip():
        raise RuntimeError("Missing required environment variable: ADMIN_API_KEY")


@asynccontextmanager
async def lifespan(app: FastAPI):
    validate_config()
    user_orm.Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Nexus Resource Management", lifespan=lifespan)

API_KEY_NAME = "X-API-KEY"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)


def get_api_key(header_key: str | None = Depends(api_key_header)):
    expected_key = os.getenv("ADMIN_API_KEY")
    if not expected_key or not expected_key.strip():
        raise HTTPException(
            status_code=500,
            detail="Server authentication is not configured",
        )
    if not header_key or not header_key.strip():
        raise HTTPException(
            status_code=403,
            detail="Could not validate credentials",
        )
    if not secrets.compare_digest(header_key, expected_key):
        raise HTTPException(
            status_code=403,
            detail="Could not validate credentials",
        )
    return header_key


@app.get("/")
def read_root():
    return {
        "status": "Nexus API is Online",
        "location": "Barcelona",
        "architecture": "Layered (Routers / Services / Repositories)",
    }

app.include_router(user_router.router, prefix="/users", tags=["Users"], dependencies=[Depends(get_api_key)])
app.include_router(resource_router.router, prefix="/resources", tags=["Resources"], dependencies=[Depends(get_api_key)])
app.include_router(booking_router.router, prefix="/bookings", tags=["Bookings"], dependencies=[Depends(get_api_key)])
app.include_router(review_router.router, prefix="/reviews", tags=["Reviews"], dependencies=[Depends(get_api_key)])
app.include_router(maintenance_router.router, prefix="/maintenance", tags=["Maintenance"], dependencies=[Depends(get_api_key)])
app.include_router(weather_router.router, prefix="/weather", tags=["Weather"], dependencies=[Depends(get_api_key)])