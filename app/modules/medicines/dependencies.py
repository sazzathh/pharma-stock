from typing import Annotated

from fastapi import Depends

from app.db.session import SessionDep
from app.modules.medicines.repositories import MedicineRepository
from app.modules.medicines.services import MedicineService

def get_medicine_repo(session: SessionDep) -> MedicineRepository:
    return MedicineRepository(session)

MedicineRepoDep = Annotated[MedicineRepository, Depends(get_medicine_repo)]

def get_medicine_service(repo: MedicineRepoDep) -> MedicineService:
    return MedicineService(repo)

MedicineServiceDep = Annotated[MedicineService, Depends(get_medicine_service)]
