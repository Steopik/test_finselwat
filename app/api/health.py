from fastapi import APIRouter
from app.repository.storage import transaction_repository
import json

router = APIRouter()


@router.get("/api/health")
def health():
    return "OK"
