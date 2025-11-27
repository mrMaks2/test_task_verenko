from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import models
from app.schemas import schemas

router = APIRouter()


@router.get("/leads", response_model=List[schemas.LeadRead])
async def list_leads(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Lead))
    leads = result.scalars().all()
    return leads


@router.get("/leads/{lead_id}", response_model=schemas.LeadRead)
async def get_lead(lead_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(models.Lead).where(models.Lead.id == lead_id)
    )
    lead = result.scalar_one_or_none()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead
