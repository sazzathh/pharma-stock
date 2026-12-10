import json
from typing import Any

from mcp import types
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import (
    StreamableHTTPASGIApp,
    StreamableHTTPSessionManager,
)
from mcp.server.transport_security import TransportSecuritySettings
from mcp.shared.exceptions import MCPError

from app.core.exceptions.errors import NotFoundError
from app.db.session import SessionLocal
from app.modules.chat.tools import PHARMACY_TOOLS, build_tool_runner
from app.modules.medicines.repositories import MedicineRepository
from app.modules.medicines.schemas import MedicineOut
from app.modules.medicines.services import MedicineService


async def list_tools(ctx, params) -> types.ListToolsResult:
    tools = [
        types.Tool(
            name=spec.name,
            description=spec.description,
            input_schema=spec.parameters,
        )
        for spec in PHARMACY_TOOLS
    ]
    return types.ListToolsResult(tools=tools)


async def call_tool(ctx, params: types.CallToolRequestParams) -> types.CallToolResult:
    async with SessionLocal() as session:
        run_tool = build_tool_runner(session)
        result: dict[str, Any] = await run_tool(
            params.name, dict(params.arguments or {})
        )
    return types.CallToolResult(
        content=[types.TextContent(text=json.dumps(result, ensure_ascii=False))],
        is_error="error" in result,
    )


MEDICINE_URI = "pharma://medicines/"


async def list_resources(ctx, params) -> types.ListResourcesResult:
    async with SessionLocal() as session:
        medicines = MedicineService(MedicineRepository(session))
        page = await medicines.list_medicines(limit=50)
    return types.ListResourcesResult(
        resources=[
            types.Resource(
                uri=f"{MEDICINE_URI}{m.id}",
                name=f"{m.brand_name} ({m.generic_name} {m.strength})",
                mime_type="application/json",
            )
            for m in page.items
        ]
    )


async def list_resource_templates(
    ctx, params
) -> types.ListResourceTemplatesResult:
    template = types.ResourceTemplate(
        uri_template=f"{MEDICINE_URI}{{id}}",
        name="medicine",
        description="One PharmaStock medicine record (price, stock, expiry, Rx flag) as JSON.",
        mime_type="application/json",
    )
    return types.ListResourceTemplatesResult(resource_templates=[template])


async def read_resource(
    ctx, params: types.ReadResourceRequestParams
) -> types.ReadResourceResult:
    uri = str(params.uri)
    if not uri.startswith(MEDICINE_URI):
        raise MCPError(-32002, f"Unknown resource: {uri}")
    raw_id = uri.removeprefix(MEDICINE_URI)
    if not raw_id.isdigit():
        raise MCPError(-32002, f"Invalid medicine ID in URI: {uri}")

    async with SessionLocal() as session:
        medicines = MedicineService(MedicineRepository(session))
        try:
            med = await medicines.get_medicine(int(raw_id))
        except NotFoundError as exc:
            raise MCPError(-32002, str(exc)) from exc

    text = MedicineOut.model_validate(med).model_dump_json()
    return types.ReadResourceResult(
        contents=[
            types.TextResourceContents(
                uri=params.uri, mime_type="application/json", text=text
            )
        ]
    )


COMPARE_PROMPT = types.Prompt(
    name="compare_medicines",
    description="Compare two medicines or generic substitutes for pharmacy staff or a customer.",
    arguments=[
        types.PromptArgument(name="medicine_a", required=True),
        types.PromptArgument(name="medicine_b", required=True),
    ],
)


async def list_prompts(ctx, params) -> types.ListPromptsResult:
    return types.ListPromptsResult(prompts=[COMPARE_PROMPT])


async def get_prompt(
    ctx, params: types.GetPromptRequestParams
) -> types.GetPromptResult:
    if params.name != COMPARE_PROMPT.name:
        raise MCPError(-32602, f"Unknown prompt: {params.name}")
    args = params.arguments or {}
    if "medicine_a" not in args or "medicine_b" not in args:
        raise MCPError(-32602, "Both medicine_a and medicine_b are required")
    text = (
        f"Compare '{args['medicine_a']}' and '{args['medicine_b']}' in our pharmacy inventory. "
        "Call check_medicine_stock for each one, compare their generic ingredient, strength, "
        "manufacturer, price in BDT, stock quantity, and Rx requirement, and recommend which one to dispense."
    )
    return types.GetPromptResult(
        messages=[
            types.PromptMessage(role="user", content=types.TextContent(text=text))
        ]
    )


server = Server(
    "pharma-stock",
    on_list_tools=list_tools,
    on_call_tool=call_tool,
    on_list_resources=list_resources,
    on_list_resource_templates=list_resource_templates,
    on_read_resource=read_resource,
    on_list_prompts=list_prompts,
    on_get_prompt=get_prompt,
)

session_manager = StreamableHTTPSessionManager(
    app=server,
    security_settings=TransportSecuritySettings(enable_dns_rebinding_protection=False),
)
mcp_asgi_app = StreamableHTTPASGIApp(session_manager)
