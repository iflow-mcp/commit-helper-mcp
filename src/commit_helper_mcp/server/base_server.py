"""
Base MCP Server Setup

Common utilities and FastMCP initialization for the Commit Helper MCP Connector.
"""

import logging
from mcp.server.fastmcp import FastMCP
from ..commitizen_service import CommitzenService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastMCP server
mcp = FastMCP("Commitizen MCP Connector")

# Initialize global service instance with environment variable support
try:
    service = CommitzenService()  # Will check COMMITIZEN_REPO_PATH automatically
    logger.info("CommitzenService initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize CommitzenService: {e}")
    raise
