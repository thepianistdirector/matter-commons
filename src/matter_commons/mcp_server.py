"""Local read-only MCP adapter. No account, network listener or filesystem tools."""

from typing import Any

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from .api import METHODS, request

server = FastMCP("Matter Commons", instructions=(
    "Pass inline JSON only. For a design use version 1, unit mm, frame tray-x, "
    "and tray and insert objects with width and tolerance decimal strings plus source. "
    "Example tray width 80, insert width 79, both tolerances 0.2. "
    "Distinguish predictions from observations. No tool applies, sends or purchases anything."
))


def register(name, description):
    @server.tool(name=name, description=description, annotations=ToolAnnotations(
        readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False,
    ))
    def operation(inputs: dict[str, Any]) -> dict[str, Any]:
        return request({"version": 1, "operation": name, "inputs": inputs})


for method, help_text in METHODS.items():
    register(method, help_text)


def main():
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
