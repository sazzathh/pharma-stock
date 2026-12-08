from typing import Annotated

from fastapi import Depends

from app.core.exceptions.errors import ConflictError, NotFoundError
from app.modules.medicines.models import Medicine
from app.modules.medicines.repositories import MedicineRepoDep, MedicineRepository
from app.modules.medicines.schemas import (
    MedicineCreate,
    MedicineListResponse,
    MedicineOut,
    MedicineUpdate,
)


class MedicineService:
    def __init__(self, repo: MedicineRepository) -> None:
        self.repo = repo

    async def list_medicines(
        self,
        *,
        search: str | None = None,
        category: str | None = None,
        in_stock_only: bool = False,
        low_stock_only: bool = False,
        limit: int = 20,
        offset: int = 0,
    ) -> MedicineListResponse:
        items, total = await self.repo.list_medicines(
            search=search,
            category=category,
            in_stock_only=in_stock_only,
            low_stock_only=low_stock_only,
            limit=limit,
            offset=offset,
        )
        return MedicineListResponse(
            items=[MedicineOut.model_validate(item) for item in items],
            total=total,
            limit=limit,
            offset=offset,
        )

    async def get_medicine(self, medicine_id: int) -> Medicine:
        medicine = await self.repo.get_by_id(medicine_id)
        if not medicine:
            raise NotFoundError("Medicine", medicine_id)
        return medicine

    async def get_substitutes(self, medicine_id: int) -> list[Medicine]:
        medicine = await self.get_medicine(medicine_id)
        return await self.repo.find_substitutes(
            generic_name=medicine.generic_name,
            strength=medicine.strength,
            exclude_id=medicine.id,
        )

    async def create_medicine(self, payload: MedicineCreate) -> Medicine:
        existing = await self.repo.get_by_brand(payload.brand_name)
        if existing:
            raise ConflictError("Medicine", payload.brand_name)
        return await self.repo.create(payload.model_dump())

    async def update_medicine(
        self, medicine_id: int, payload: MedicineUpdate
    ) -> Medicine:
        medicine = await self.get_medicine(medicine_id)
        updates = payload.model_dump(exclude_unset=True)
        if "brand_name" in updates:
            existing = await self.repo.get_by_brand(updates["brand_name"])
            if existing and existing.id != medicine_id:
                raise ConflictError("Medicine", updates["brand_name"])
        return await self.repo.update(medicine, updates)

    async def delete_medicine(self, medicine_id: int) -> None:
        medicine = await self.get_medicine(medicine_id)
        await self.repo.delete(medicine)


def get_medicine_service(repo: MedicineRepoDep) -> MedicineService:
    return MedicineService(repo)


MedicineServiceDep = Annotated[MedicineService, Depends(get_medicine_service)]
