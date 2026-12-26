"""In-process Python client for the application API and its background runs."""
import atexit
from typing import Any
import httpx
from anyio.from_thread import start_blocking_portal
from .main import app


class LocalClient:
    def __init__(self):
        self._context = start_blocking_portal()
        self._portal = self._context.__enter__()
        self._portal.call(self._start)
        self._closed = False
        atexit.register(self.close)

    async def _start(self):
        self._lifespan = app.router.lifespan_context(app)
        await self._lifespan.__aenter__()
        self._http = httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                       base_url="http://edgegen.local", timeout=60)

    async def _request(self, method, path, body):
        return await self._http.request(method, path, json=body) if body is not None else await self._http.request(method, path)

    def request(self, method: str, path: str, body: Any = None, binary=False):
        response = self._portal.call(self._request, method, path, body)
        if not response.is_success:
            try:
                detail = response.json().get("detail", response.text)
            except ValueError:
                detail = response.text
            raise ValueError(str(detail))
        return response.content if binary else response.json()

    def get(self, path):
        return self.request("GET", path)

    def post(self, path, body=None):
        return self.request("POST", path, body)

    def delete(self, path):
        return self.request("DELETE", path)

    def export(self, ident, fmt):
        return self.request("GET", f"/api/artifacts/{ident}/export/{fmt}", binary=True)

    async def _shutdown(self):
        await self._http.aclose()
        await self._lifespan.__aexit__(None, None, None)

    def close(self):
        if not self._closed:
            self._closed = True
            self._portal.call(self._shutdown)
            self._context.__exit__(None, None, None)
