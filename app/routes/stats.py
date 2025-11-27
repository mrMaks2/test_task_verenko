from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import models
from app.schemas import schemas

router = APIRouter()


@router.get("/stats/operators", response_model=List[schemas.OperatorStatsItem])
async def operators_stats(db: AsyncSession = Depends(get_db)):
    stmt = (
        select(
            models.Operator.id.label("op_id"),
            models.Operator.name.label("op_name"),
            models.Source.id.label("src_id"),
            models.Source.name.label("src_name"),
            func.count(models.Contact.id).label("cnt"),
        )
        .join(models.Contact, models.Contact.operator_id == models.Operator.id)
        .join(models.Source, models.Contact.source_id == models.Source.id)
        .group_by("op_id", "op_name", "src_id", "src_name")
    )

    result = await db.execute(stmt)
    rows = result.all()

    return [
        schemas.OperatorStatsItem(
            operator_id=row.op_id,
            operator_name=row.op_name,
            source_id=row.src_id,
            source_name=row.src_name,
            contacts_count=row.cnt,
        )
        for row in rows
    ]
