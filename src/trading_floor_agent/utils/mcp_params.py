"""MCP server configuration parameters."""

import os
from dotenv import load_dotenv
from trading_floor_agent.utils.market import is_paid_polygon, is_realtime_polygon

load_dotenv(override=True)

brave_env = {"BRAVE_API_KEY": os.getenv("BRAVE_API_KEY")}
polygon_api_key = os.getenv("POLYGON_API_KEY")

# The MCP server for the Trader to read Market Data
if is_paid_polygon or is_realtime_polygon:
    market_mcp = {
        "command": "uvx",
        "args": ["--from", "git+https://github.com/polygon-io/mcp_polygon@v0.1.0", "mcp_polygon"],
        "env": {"POLYGON_API_KEY": polygon_api_key} if polygon_api_key else {},
    }
else:
    market_mcp = {"command": "uv", "args": ["run", "-m", "trading_floor_agent.mcp_servers.market_server"]}


# The full set of MCP servers for the trader: Accounts, Push Notification and the Market
trader_mcp_server_params = [
    {"command": "uv", "args": ["run", "-m", "trading_floor_agent.mcp_servers.accounts_server"]},
    {"command": "uv", "args": ["run", "-m", "trading_floor_agent.mcp_servers.push_server"]},
    market_mcp,
]


# The full set of MCP servers for the researcher: Fetch, Brave Search and Memory
def researcher_mcp_server_params(name: str):
    """Get MCP server parameters for researcher."""
    return [
        {"command": "uvx", "args": ["mcp-server-fetch"]},
        {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-brave-search"],
            "env": brave_env if brave_env.get("BRAVE_API_KEY") else {},
        },
        {
            "command": "npx",
            "args": ["-y", "mcp-memory-libsql"],
            "env": {"LIBSQL_URL": f"file:./memory/{name}.db"},
        },
    ]
