from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models import models
from app.schemas import schemas
from app.services import services

router = APIRouter()


@router.post("/contacts", response_model=schemas.ContactRead)
async def create_contact(
    contact_in: schemas.ContactCreate,
    db: AsyncSession = Depends(get_db),
):

    lead = await services.get_or_create_lead(
        db=db,
        external_lead_id=contact_in.external_lead_id,
        name=contact_in.lead_name,
        email=contact_in.lead_email,
        phone=contact_in.lead_phone,
    )

    result_src = await db.execute(
        select(models.Source).where(models.Source.id == contact_in.source_id)
    )
    src = result_src.scalar_one_or_none()
    if not src:
        raise HTTPException(status_code=404, detail="Source not found")

    available = await services.get_available_operators_for_source(
        db=db,
        source_id=src.id,
    )

    operator = services.choose_operator_weighted(available)

    contact = models.Contact(
        lead_id=lead.id,
        source_id=src.id,
        operator_id=operator.id if operator else None,
        payload=contact_in.message,
        status="open",
    )
    db.add(contact)
    await db.commit()

    result = await db.execute(
        select(models.Contact)
        .options(
            selectinload(models.Contact.lead),
            selectinload(models.Contact.source),
            selectinload(models.Contact.operator),
        )
        .where(models.Contact.id == contact.id)
    )
    contact_full = result.scalar_one()

    return contact_full


@router.get("/contacts", response_model=List[schemas.ContactRead])
async def list_contacts(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(models.Contact).options(
            selectinload(models.Contact.lead),
            selectinload(models.Contact.source),
            selectinload(models.Contact.operator),
        )
    )
    contacts = result.scalars().all()
    return contacts


@router.patch("/contacts/{contact_id}/close", response_model=schemas.ContactRead)
async def close_contact(contact_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(models.Contact).where(models.Contact.id == contact_id)
    )
    contact = result.scalar_one_or_none()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")

    contact.status = "closed"
    db.add(contact)
    await db.commit()

    result_full = await db.execute(
        select(models.Contact)
        .options(
            selectinload(models.Contact.lead),
            selectinload(models.Contact.source),
            selectinload(models.Contact.operator),
        )
        .where(models.Contact.id == contact.id)
    )
    contact_full = result_full.scalar_one()

    return contact_full