"""
Main entry point for the Commitizen MCP Connector server.
"""

import asyncio
from src.commitizen_mcp_connector.commitizen_server import mcp

# Export the server for MCP dev tools
server = mcp

async def main():
    """Run the MCP server in stdio mode."""
    # Run the FastMCP server
    await mcp.run()

if __name__ == "__main__":
    asyncio.run(main())
