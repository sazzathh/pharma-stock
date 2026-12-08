"""Load sample medicines into the database. Safe to run more than once."""

import asyncio
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert

from app.db.session import SessionLocal, engine
from app.modules.medicines.models import Medicine

DATA_FILE = Path(__file__).parent / "data" / "medicines.json"


async def main() -> None:
    rows = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    for row in rows:
        row["unit_price"] = Decimal(str(row["unit_price"]))
        row["expiry_date"] = date.fromisoformat(row["expiry_date"])

    async with SessionLocal() as session:
        stmt = (
            insert(Medicine)
            .values(rows)
            .on_conflict_do_nothing(index_elements=["brand_name"])
            .returning(Medicine.brand_name)
        )
        inserted = (await session.execute(stmt)).scalars().all()
        await session.commit()

        total = await session.scalar(select(func.count()).select_from(Medicine))

    print(f"Inserted {len(inserted)} new medicines. Total in inventory: {total}.")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
