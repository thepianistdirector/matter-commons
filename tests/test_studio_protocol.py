import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from matter_commons.api import request
from matter_commons.organizer import drawing, example
from matter_commons.records import revision

EXAMPLES = Path(__file__).resolve().parents[1] / "examples/studio"
SAMPLES = {"fit.check": "accepted", "design.compare": "compare", "fit.reconcile": "feedback",
           "quote.draft": "offers", "agent.brief": "prompt", "agent.preview": "preview"}


def test_read_only_api_rejects_unknown_protocol_and_writes():
    for method in ["accept-design", "packet.export", "prototype.export", "verify-packet", "quote.send"]:
        assert "error" in request({"version": 1, "operation": method, "inputs": {}})
    assert "error" in request({"version": 2, "operation": "fit.check", "inputs": {}})
    assert "error" in request({"version": 1, "operation": "fit.check", "inputs": {"path": "x"}})


async def round_trip():
    server = StdioServerParameters(command=sys.executable, args=["-m", "matter_commons.mcp_server"])
    async with stdio_client(server) as (reader, writer), ClientSession(reader, writer) as session:
        await session.initialize()
        listing = await session.list_tools()
        assert {t.name for t in listing.tools} == set(SAMPLES)
        assert all(t.annotations.readOnlyHint for t in listing.tools)
        for name, filename in SAMPLES.items():
            inputs = json.loads((EXAMPLES / (filename + ".json")).read_bytes())
            expected = request({"version": 1, "operation": name, "inputs": inputs})
            assert "result" in expected
            result = await session.call_tool(name, arguments={"inputs": inputs})
            assert not result.isError
            assert result.structuredContent == expected
            if name == "fit.check":
                report = result.structuredContent["result"]
                assert report["revision"] == revision(inputs["design"])
                assert "0.7 mm total gap" in drawing(report)
        design = example()
        design["tray"] = design["insert"] = dict(width="79", tolerance="0", source="Common")
        inputs = {"design": design, "proposal": {
            "base": revision(design), "insert_width_mm": "79.8", "reason": "Compare widths",
        }}
        local = request({"version": 1, "operation": "agent.preview", "inputs": inputs})
        remote = await session.call_tool("agent.preview", arguments={"inputs": inputs})
        assert not remote.isError and remote.structuredContent == local
        assert local["result"]["gap_mm"] == "-0.8" and not local["result"]["ok"]

        invalid = await session.call_tool("fit.check", arguments={"inputs": {"path": "input.json"}})
        assert "error" in invalid.structuredContent


def test_mcp_round_trip():
    asyncio.run(asyncio.wait_for(round_trip(), 30))


def test_api_preserves_a_one_micron_conflict_under_low_precision():
    from decimal import localcontext

    inputs = json.loads((EXAMPLES / "accepted.json").read_bytes())
    inputs["design"]["insert"]["width"] = "79.601"
    with localcontext() as ctx:
        ctx.prec = 4
        result = request({"version": 1, "operation": "fit.check", "inputs": inputs})["result"]
    assert not result["ok"] and result["gap_mm"] == "-0.001"
