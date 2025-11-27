from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import models
from app.schemas import schemas

router = APIRouter()


@router.post("/sources", response_model=schemas.SourceRead)
async def create_source(
    source_in: schemas.SourceCreate,
    db: AsyncSession = Depends(get_db),
):
    src = models.Source(name=source_in.name)
    db.add(src)
    await db.commit()
    await db.refresh(src)
    return src


@router.get("/sources", response_model=List[schemas.SourceRead])
async def list_sources(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Source))
    sources = result.scalars().all()
    return sources


@router.put("/sources/{source_id}/operators")
async def set_source_operator_weights(
    source_id: int,
    config: schemas.SourceOperatorConfig,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(models.Source).where(models.Source.id == source_id)
    )
    src = result.scalar_one_or_none()
    if not src:
        raise HTTPException(status_code=404, detail="Source not found")

    await db.execute(
        models.OperatorSource.__table__.delete().where(
            models.OperatorSource.source_id == source_id
        )
    )

    for item in config.operators:
        op_result = await db.execute(
            select(models.Operator).where(models.Operator.id == item.operator_id)
        )
        op = op_result.scalar_one_or_none()
        if not op:
            raise HTTPException(
                status_code=400,
                detail=f"Operator {item.operator_id} not found",
            )

        cfg = models.OperatorSource(
            operator_id=item.operator_id,
            source_id=source_id,
            weight=item.weight,
        )
        db.add(cfg)

    await db.commit()
    return {"status": "ok"}
