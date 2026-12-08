from typing import Annotated

from fastapi import Depends
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import SessionDep
from app.modules.medicines.models import Medicine


class MedicineRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, medicine_id: int) -> Medicine | None:
        result = await self.session.execute(
            select(Medicine).where(Medicine.id == medicine_id)
        )
        return result.scalar_one_or_none()

    async def get_by_brand(self, brand_name: str) -> Medicine | None:
        result = await self.session.execute(
            select(Medicine).where(func.lower(Medicine.brand_name) == brand_name.lower())
        )
        return result.scalar_one_or_none()

    async def list_medicines(
        self,
        *,
        search: str | None = None,
        category: str | None = None,
        in_stock_only: bool = False,
        low_stock_only: bool = False,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Medicine], int]:
        stmt = select(Medicine)
        count_stmt = select(func.count()).select_from(Medicine)

        filters = []
        if search:
            pattern = f"%{search.strip()}%"
            filters.append(
                or_(
                    Medicine.brand_name.ilike(pattern),
                    Medicine.generic_name.ilike(pattern),
                    Medicine.manufacturer.ilike(pattern),
                )
            )
        if category:
            filters.append(Medicine.category.ilike(f"%{category.strip()}%"))
        if in_stock_only:
            filters.append(Medicine.stock_quantity > 0)
        if low_stock_only:
            filters.append(Medicine.stock_quantity <= Medicine.reorder_level)

        if filters:
            stmt = stmt.where(*filters)
            count_stmt = count_stmt.where(*filters)

        total = await self.session.scalar(count_stmt) or 0
        stmt = stmt.order_by(Medicine.brand_name.asc()).limit(limit).offset(offset)
        items = list((await self.session.execute(stmt)).scalars().all())
        return items, total

    async def find_substitutes(
        self, generic_name: str, strength: str, exclude_id: int | None = None
    ) -> list[Medicine]:
        stmt = select(Medicine).where(
            func.lower(Medicine.generic_name) == generic_name.lower(),
            func.lower(Medicine.strength) == strength.lower(),
            Medicine.stock_quantity > 0,
        )
        if exclude_id is not None:
            stmt = stmt.where(Medicine.id != exclude_id)
        stmt = stmt.order_by(Medicine.unit_price.asc())
        return list((await self.session.execute(stmt)).scalars().all())

    async def create(self, data: dict) -> Medicine:
        medicine = Medicine(**data)
        self.session.add(medicine)
        await self.session.flush()
        await self.session.refresh(medicine)
        return medicine

    async def update(self, medicine: Medicine, data: dict) -> Medicine:
        for key, value in data.items():
            setattr(medicine, key, value)
        await self.session.flush()
        await self.session.refresh(medicine)
        return medicine

    async def delete(self, medicine: Medicine) -> None:
        await self.session.delete(medicine)
        await self.session.flush()


def get_medicine_repo(session: SessionDep) -> MedicineRepository:
    return MedicineRepository(session)


MedicineRepoDep = Annotated[MedicineRepository, Depends(get_medicine_repo)]
