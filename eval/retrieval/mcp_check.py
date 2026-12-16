"""Start the MCP server over stdio with a real MCP client and call every tool once."""
import asyncio, json, os, sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[2]


async def main():
    params = StdioServerParameters(command=sys.executable, args=["-m", "specdrift.mcp_server"], cwd=str(ROOT / "engine"),
                                   env={**os.environ, "SPECDRIFT_SUITES": ",".join(str(ROOT / f"eval/{l}/suite.toml") for l in ["numpy", "networkx"]),
                                        "SPECDRIFT_REDIS": "redis://localhost:56379/1"})
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            tools = await s.list_tools()
            print("tools:", [t.name for t in tools.tools])
            for name, args in [("list_libraries", {}), ("list_api_changes", {"library": "numpy", "kind": "REMOVED", "limit": 3}),
                               ("lookup_symbol", {"library": "numpy", "symbol": "numpy.NaN"}),
                               ("retrieve_examples", {"library": "numpy", "symbol": "numpy.NaN", "k": 3})]:
                res = await s.call_tool(name, args)
                text = res.content[0].text if res.content else json.dumps(res.structured_content)
                print(f"--- {name} {args} error={res.is_error}\n{text[:400]}")

asyncio.run(main())
