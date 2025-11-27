import random
from typing import Optional, List

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import models


async def get_or_create_lead(
    db: AsyncSession,
    external_lead_id: str,
    name: str | None = None,
    email: str | None = None,
    phone: str | None = None,
) -> models.Lead:
    result = await db.execute(
        select(models.Lead).where(models.Lead.external_id == external_lead_id)
    )
    lead = result.scalar_one_or_none()

    if lead:
        updated = False
        if name is not None and lead.name != name:
            lead.name = name
            updated = True
        if email is not None and lead.email != email:
            lead.email = email
            updated = True
        if phone is not None and lead.phone != phone:
            lead.phone = phone
            updated = True

        if updated:
            db.add(lead)
            await db.commit()
            await db.refresh(lead)

        return lead

    lead = models.Lead(
        external_id=external_lead_id,
        name=name,
        email=email,
        phone=phone,
    )
    db.add(lead)
    await db.commit()
    await db.refresh(lead)
    return lead


async def get_available_operators_for_source(
    db: AsyncSession,
    source_id: int,
) -> List[tuple[models.Operator, int]]:
    
    stmt = (
        select(models.Operator, models.OperatorSource.weight)
        .join(
            models.OperatorSource,
            models.Operator.id == models.OperatorSource.operator_id,
        )
        .where(
            models.OperatorSource.source_id == source_id,
            models.Operator.is_active.is_(True),
        )
    )

    result = await db.execute(stmt)
    rows: list[tuple[models.Operator, int]] = result.all()

    result_list: List[tuple[models.Operator, int]] = []

    for op, weight in rows:
        count_result = await db.execute(
            select(func.count(models.Contact.id)).where(
                models.Contact.operator_id == op.id,
                models.Contact.status == "open",
            )
        )
        active_contacts_count = count_result.scalar() or 0

        if active_contacts_count < op.max_active_load and weight > 0:
            result_list.append((op, weight))

    return result_list


def choose_operator_weighted(
    operators_with_weights: List[tuple[models.Operator, int]]
) -> Optional[models.Operator]:
    if not operators_with_weights:
        return None

    total_weight = sum(weight for _, weight in operators_with_weights)
    rand = random.uniform(0, total_weight)
    cumulative = 0.0

    for op, weight in operators_with_weights:
        cumulative += weight
        if rand <= cumulative:
            return op

    return operators_with_weights[-1][0]