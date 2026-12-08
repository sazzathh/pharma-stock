from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI

from app.mcp.server import mcp_asgi_app, session_manager


@asynccontextmanager
async def mcp_lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Run the MCP Streamable HTTP session manager for the lifetime of FastAPI."""
    async with session_manager.run():
        yield


__all__ = ["mcp_asgi_app", "mcp_lifespan"]
