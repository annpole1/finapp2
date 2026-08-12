from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, schemas, security
from ..database import get_db

router = APIRouter(prefix="/receipts", tags=["receipts"])


@router.post("/text")
def recognize_receipt_text(payload: dict):
    """Место под OCR: принимает base64-изображение чека, возвращает распознанный текст."""
    return {"text": "", "note": "OCR будет подключён на следующем шаге"}
