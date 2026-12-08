from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class MedicineCreate(BaseModel):
    brand_name: str = Field(..., min_length=1, max_length=150)
    generic_name: str = Field(..., min_length=1, max_length=150)
    manufacturer: str = Field(..., min_length=1, max_length=120)
    category: str = Field(..., min_length=1, max_length=80)
    dosage_form: str = Field(..., min_length=1, max_length=50)
    strength: str = Field(..., min_length=1, max_length=50)
    unit_price: Decimal = Field(..., gt=0, decimal_places=2)
    stock_quantity: int = Field(default=0, ge=0)
    reorder_level: int = Field(default=20, ge=0)
    expiry_date: date
    requires_prescription: bool = False
    shelf_location: str | None = Field(default=None, max_length=50)
    notes: str | None = None


class MedicineUpdate(BaseModel):
    brand_name: str | None = Field(default=None, min_length=1, max_length=150)
    generic_name: str | None = Field(default=None, min_length=1, max_length=150)
    manufacturer: str | None = Field(default=None, min_length=1, max_length=120)
    category: str | None = Field(default=None, min_length=1, max_length=80)
    dosage_form: str | None = Field(default=None, min_length=1, max_length=50)
    strength: str | None = Field(default=None, min_length=1, max_length=50)
    unit_price: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    stock_quantity: int | None = Field(default=None, ge=0)
    reorder_level: int | None = Field(default=None, ge=0)
    expiry_date: date | None = None
    requires_prescription: bool | None = None
    shelf_location: str | None = Field(default=None, max_length=50)
    notes: str | None = None


class MedicineOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    brand_name: str
    generic_name: str
    manufacturer: str
    category: str
    dosage_form: str
    strength: str
    unit_price: Decimal
    stock_quantity: int
    reorder_level: int
    expiry_date: date
    requires_prescription: bool
    shelf_location: str | None
    notes: str | None
    created_at: datetime
    updated_at: datetime


class MedicineListResponse(BaseModel):
    items: list[MedicineOut]
    total: int
    limit: int
    offset: int
