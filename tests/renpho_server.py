"""Share the real loopback POST setup used by Renpho API fixtures."""

from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

from aiohttp import web
from aiohttp.test_utils import TestServer
from pytest import MonkeyPatch

from custom_components.renpho_health import api as api_module


@asynccontextmanager
async def renpho_post_server(
    handler: Callable[[web.Request], Awaitable[web.StreamResponse]],
    monkeypatch: MonkeyPatch,
) -> AsyncIterator[None]:
    """Route the Renpho client's POSTs to a real loopback server."""
    app = web.Application()
    app.router.add_post("/{path:.*}", handler)
    async with TestServer(app) as server:
        monkeypatch.setattr(api_module, "API_BASE", str(server.make_url("")))
        yield
