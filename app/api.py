from fastapi import APIRouter


api_router = APIRouter(
    prefix="/api",
)

from app_boilerplate.routers.email import email_router

api_router.include_router(email_router)
