"""
Main entry point for the Commitizen MCP Connector server.
"""

from src.commitizen_mcp_connector.commitizen_server import mcp

# Export the server for MCP dev tools
server = mcp

def main():
    print("Commitizen MCP Connector server initialized!")
    print(f"Server has {len(mcp._tools)} tools and {len(mcp._resources)} resources")


if __name__ == "__main__":
    main()
