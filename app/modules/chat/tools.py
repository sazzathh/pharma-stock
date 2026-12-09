from datetime import date, timedelta
from typing import Any

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.integrations.llm.base import ToolRunner, ToolSpec
from app.modules.medicines.models import Medicine

PHARMACY_TOOLS: list[ToolSpec] = [
    ToolSpec(
        name="check_medicine_stock",
        description="Search pharmacy inventory by brand name, generic name, or manufacturer.",
        parameters={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Brand name (e.g., Napa, Sergel) or generic name (e.g., Paracetamol).",
                }
            },
            "required": ["query"],
        },
    ),
    ToolSpec(
        name="find_generic_substitutes",
        description="Find in-stock medicine brands sharing the exact same generic ingredient and strength.",
        parameters={
            "type": "object",
            "properties": {
                "generic_name": {
                    "type": "string",
                    "description": "Generic ingredient name (e.g., Esomeprazole, Paracetamol).",
                },
                "strength": {
                    "type": "string",
                    "description": "Optional strength filter (e.g., 20mg, 500mg).",
                },
            },
            "required": ["generic_name"],
        },
    ),
    ToolSpec(
        name="get_inventory_alerts",
        description="List medicines that are out of stock, below reorder level, or expiring soon.",
        parameters={
            "type": "object",
            "properties": {
                "days_to_expiry": {
                    "type": "integer",
                    "description": "Days ahead to check for expiring stock (default 180).",
                }
            },
        },
    ),
    ToolSpec(
        name="search_pharmacy_guidelines",
        description="Search Bangladesh pharmacy SOPs, DGDA prescription/antibiotic dispensing rules, cold-chain storage guidelines, and return/expiry policies.",
        parameters={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Policy or clinical dispensing question (e.g., 'antibiotic prescription rule', 'insulin storage temperature', 'return policy').",
                }
            },
            "required": ["query"],
        },
    ),

]


def build_tool_runner(session: AsyncSession) -> ToolRunner:
    async def run_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
        if name == "check_medicine_stock":
            query = str(args.get("query", "")).strip()
            pattern = f"%{query}%"
            stmt = (
                select(Medicine)
                .where(
                    or_(
                        Medicine.brand_name.ilike(pattern),
                        Medicine.generic_name.ilike(pattern),
                        Medicine.manufacturer.ilike(pattern),
                    )
                )
                .order_by(Medicine.brand_name.asc())
                .limit(10)
            )
            items = (await session.execute(stmt)).scalars().all()
            return {
                "matches": [
                    {
                        "id": m.id,
                        "brand_name": m.brand_name,
                        "generic_name": m.generic_name,
                        "manufacturer": m.manufacturer,
                        "dosage_form": m.dosage_form,
                        "strength": m.strength,
                        "unit_price_bdt": float(m.unit_price),
                        "stock_quantity": m.stock_quantity,
                        "expiry_date": m.expiry_date.isoformat(),
                        "requires_prescription": m.requires_prescription,
                        "shelf_location": m.shelf_location,
                    }
                    for m in items
                ]
            }

        if name == "find_generic_substitutes":
            generic_name = str(args.get("generic_name", "")).strip()
            strength = str(args.get("strength", "")).strip()
            stmt = select(Medicine).where(
                func.lower(Medicine.generic_name) == generic_name.lower(),
                Medicine.stock_quantity > 0,
            )
            if strength:
                stmt = stmt.where(func.lower(Medicine.strength) == strength.lower())
            stmt = stmt.order_by(Medicine.unit_price.asc())
            items = (await session.execute(stmt)).scalars().all()
            return {
                "substitutes": [
                    {
                        "brand_name": m.brand_name,
                        "generic_name": m.generic_name,
                        "manufacturer": m.manufacturer,
                        "strength": m.strength,
                        "unit_price_bdt": float(m.unit_price),
                        "stock_quantity": m.stock_quantity,
                        "shelf_location": m.shelf_location,
                        "requires_prescription": m.requires_prescription,
                    }
                    for m in items
                ]
            }

        if name == "get_inventory_alerts":
            days = int(args.get("days_to_expiry", 180))
            low_items = (
                await session.execute(
                    select(Medicine).where(
                        Medicine.stock_quantity <= Medicine.reorder_level
                    )
                )
            ).scalars().all()
            cutoff = date.today() + timedelta(days=days)
            exp_items = (
                await session.execute(
                    select(Medicine).where(Medicine.expiry_date <= cutoff)
                )
            ).scalars().all()
            return {
                "low_or_out_of_stock": [
                    {
                        "brand_name": m.brand_name,
                        "generic_name": m.generic_name,
                        "stock_quantity": m.stock_quantity,
                        "reorder_level": m.reorder_level,
                    }
                    for m in low_items
                ],
                "expiring_soon": [
                    {
                        "brand_name": m.brand_name,
                        "expiry_date": m.expiry_date.isoformat(),
                        "stock_quantity": m.stock_quantity,
                    }
                    for m in exp_items
                ],
            }

        
        if name == "search_pharmacy_guidelines":
            from app.integrations.embeddings.dependencies import get_embedding_client
            from app.modules.knowledge.repositories import KnowledgeRepository
            from app.modules.knowledge.services import KnowledgeService

            kb = KnowledgeService(
                repo=KnowledgeRepository(session),
                embedder=get_embedding_client(),
            )
            res = await kb.search(query=str(args.get("query", "")), top_k=3)
            return res.model_dump()

        return {"error": f"Unknown tool: {name}"}
    return run_tool
