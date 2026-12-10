from fastapi import APIRouter, Query, status

from app.modules.medicines.schemas import (
    MedicineCreate,
    MedicineListResponse,
    MedicineOut,
    MedicineUpdate,
)

from app.modules.medicines.dependencies import MedicineServiceDep
from app.modules.users.dependencies import AdminUserDep

router = APIRouter(prefix="/medicines", tags=["medicines"])


@router.get("", response_model=MedicineListResponse)
async def list_medicines(
    service: MedicineServiceDep,
    search: str | None = Query(
        default=None, description="Search by brand, generic, or manufacturer"
    ),
    category: str | None = Query(
        default=None, description="Filter by therapeutic category"
    ),
    in_stock_only: bool = Query(
        default=False, description="Only show items with stock > 0"
    ),
    low_stock_only: bool = Query(
        default=False, description="Only show items at or below reorder level"
    ),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> MedicineListResponse:
    return await service.list_medicines(
        search=search,
        category=category,
        in_stock_only=in_stock_only,
        low_stock_only=low_stock_only,
        limit=limit,
        offset=offset,
    )


@router.get("/{medicine_id}", response_model=MedicineOut)
async def get_medicine(medicine_id: int, service: MedicineServiceDep) -> MedicineOut:
    medicine = await service.get_medicine(medicine_id)
    return MedicineOut.model_validate(medicine)


@router.get("/{medicine_id}/substitutes", response_model=list[MedicineOut])
async def get_generic_substitutes(
    medicine_id: int, service: MedicineServiceDep
) -> list[MedicineOut]:
    substitutes = await service.get_substitutes(medicine_id)
    return [MedicineOut.model_validate(item) for item in substitutes]


@router.post("", response_model=MedicineOut, status_code=status.HTTP_201_CREATED)
async def create_medicine(
    payload: MedicineCreate, service: MedicineServiceDep, _: AdminUserDep
) -> MedicineOut:
    medicine = await service.create_medicine(payload)
    return MedicineOut.model_validate(medicine)


@router.patch("/{medicine_id}", response_model=MedicineOut)
async def update_medicine(
    medicine_id: int,
    payload: MedicineUpdate,
    service: MedicineServiceDep,
    _: AdminUserDep,
) -> MedicineOut:
    medicine = await service.update_medicine(medicine_id, payload)
    return MedicineOut.model_validate(medicine)


@router.delete("/{medicine_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_medicine(
    medicine_id: int, service: MedicineServiceDep, _: AdminUserDep
) -> None:
    await service.delete_medicine(medicine_id)
