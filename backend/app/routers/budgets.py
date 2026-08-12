from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas, security
from ..database import get_db

router = APIRouter(prefix="/budgets", tags=["budgets"])


@router.post("", response_model=schemas.BudgetOut)
def create_budget(
    payload: schemas.BudgetCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_user),
):
    if payload.category is not None and payload.category not in models.CATEGORIES:
        raise HTTPException(status_code=400, detail="Неизвестная категория")

    budget = models.Budget(
        user_id=current_user.id,
        period=payload.period,
        category=payload.category,
        limit_amount=payload.limit_amount,
    )
    db.add(budget)
    db.commit()
    db.refresh(budget)
    return budget


@router.get("", response_model=List[schemas.BudgetOut])
def list_budgets(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_user),
):
    return (
        db.query(models.Budget)
        .filter(models.Budget.user_id == current_user.id)
        .all()
    )


@router.delete("/{budget_id}")
def delete_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_user),
):
    budget = (
        db.query(models.Budget)
        .filter(models.Budget.id == budget_id, models.Budget.user_id == current_user.id)
        .first()
    )
    if budget is None:
        raise HTTPException(status_code=404, detail="Бюджет не найден")
    db.delete(budget)
    db.commit()
    return {"ok": True}
