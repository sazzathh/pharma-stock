from datetime import date
from decimal import Decimal

from sqlalchemy import Boolean, Date, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimeStampMixin


class Medicine(Base, TimeStampMixin):
    __tablename__ = "medicines"

    id: Mapped[int] = mapped_column(primary_key=True)
    brand_name: Mapped[str] = mapped_column(String(150),unique=True, index=True)
    generic_name: Mapped[str] = mapped_column(String(150), index=True)
    manufacturer: Mapped[str] = mapped_column(String(120), index=True)
    category: Mapped[str] = mapped_column(String(80), index=True)
    dosage_form: Mapped[str] = mapped_column(String(50))  # Tablet, Capsule, Syrup
    strength: Mapped[str] = mapped_column(String(50))  #  "500mg", "20mg"
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))  
    stock_quantity: Mapped[int] = mapped_column(Integer, default=0)
    reorder_level: Mapped[int] = mapped_column(Integer, default=20)
    expiry_date: Mapped[date] = mapped_column(Date)
    requires_prescription: Mapped[bool] = mapped_column(Boolean, default=False)
    shelf_location: Mapped[str | None] = mapped_column(String(50), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
