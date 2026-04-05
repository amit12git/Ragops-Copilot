from __future__ import annotations

import httpx
from app.config import settings
from app.models import ToolExecutionResponse


class ToolExecutor:
    """
    Minimal MCP-like adapter.
    Replace these endpoints with your internal service gateway.
    """

    def __init__(self) -> None:
        self.base_url = settings.allowed_tool_base_url.rstrip("/")

    async def execute(self, tool_name: str, parameters: dict) -> ToolExecutionResponse:
        endpoint_map = {
            "restart_pod": "/tools/restart-pod",
            "scale_deployment": "/tools/scale-deployment",
            "get_pod_logs": "/tools/get-pod-logs",
        }
        endpoint = endpoint_map.get(tool_name)
        if not endpoint:
            return ToolExecutionResponse(success=False, tool_name=tool_name, message="Unsupported tool")

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(f"{self.base_url}{endpoint}", json=parameters)
            response.raise_for_status()
            data = response.json()
            return ToolExecutionResponse(success=True, tool_name=tool_name, response=data, message="Executed")
