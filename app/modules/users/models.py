
from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimeStampMixin

class User(Base,TimeStampMixin):
	__tablename__ = "users"

	id: Mapped[int] = mapped_column(primary_key=True)
	email: Mapped[str] = mapped_column(String(255),index=True, unique=True)
	full_name: Mapped[str] = mapped_column(String(255))
	password_hash: Mapped[str] = mapped_column(String(255))
	role: Mapped[str] = mapped_column(String(255), default="staff")
	is_active: Mapped[bool] = mapped_column(Boolean, default=True)
