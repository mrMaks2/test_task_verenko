from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import models
from app.schemas import schemas

router = APIRouter()


@router.post("/operators", response_model=schemas.OperatorRead)
async def create_operator(
    operator_in: schemas.OperatorCreate,
    db: AsyncSession = Depends(get_db),
):
    op = models.Operator(
        name=operator_in.name,
        is_active=operator_in.is_active,
        max_active_load=operator_in.max_active_load,
    )
    db.add(op)
    await db.commit()
    await db.refresh(op)
    return op


@router.get("/operators", response_model=List[schemas.OperatorRead])
async def list_operators(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Operator))
    operators = result.scalars().all()
    return operators


@router.patch("/operators/{operator_id}", response_model=schemas.OperatorRead)
async def update_operator(
    operator_id: int,
    operator_in: schemas.OperatorUpdate,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(models.Operator).where(models.Operator.id == operator_id)
    )
    op = result.scalar_one_or_none()
    if not op:
        raise HTTPException(status_code=404, detail="Operator not found")

    if operator_in.name is not None:
        op.name = operator_in.name
    if operator_in.is_active is not None:
        op.is_active = operator_in.is_active
    if operator_in.max_active_load is not None:
        op.max_active_load = operator_in.max_active_load

    db.add(op)
    await db.commit()
    await db.refresh(op)
    return op
