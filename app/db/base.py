
import datetime

from datetime import datetime
from sqlalchemy import TIMESTAMP, func
from sqlalchemy.orm import DeclarativeBase, Mapped,mapped_column


class Base(DeclarativeBase):
	pass

class TimestampMixin:
	"""Mixin to add created_at and updated_at columns to a model."""

	created_at: Mapped[datetime] = mapped_column(
		TIMESTAMP(timezone=True),
		nullable=False,
		server_default=func.now(),
	)
	updated_at: Mapped[datetime] = mapped_column(
		TIMESTAMP(timezone=True),
		nullable=False,
		server_default=func.now(),
		onupdate=func.now(),
	)

