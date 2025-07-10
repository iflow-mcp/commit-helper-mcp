"""
Commitizen MCP Server

FastMCP server that exposes Commitizen functionality through MCP tools and resources.
This is now a modular server that imports tools and resources from focused modules.
"""

import logging
import asyncio

# Import all tools and resources from modules
from .server.base_server import mcp
from .server import message_tools
from .server import git_tools
from .server import workflow_tools
from .server import enhanced_tools
from .server import resources

# Configure logging
logger = logging.getLogger(__name__)

# Export the server for main.py
__all__ = ['mcp']

if __name__ == "__main__":
    # This allows the server to be run directly for testing
    async def main():
        logger.info("Starting Commitizen MCP Server...")
        logger.info("Server initialized successfully")
        
        # List available tools and resources
        try:
            tools = getattr(mcp, '_tools', {})
            resources_dict = getattr(mcp, '_resources', {})
            
            logger.info(f"Server has {len(tools)} tools and {len(resources_dict)} resources")
            
            if tools:
                logger.info("Available tools:")
                for tool_name in tools.keys():
                    logger.info(f"  - {tool_name}")
            
            if resources_dict:
                logger.info("Available resources:")
                for resource_pattern in resources_dict.keys():
                    logger.info(f"  - {resource_pattern}")
        except Exception as e:
            logger.info(f"Could not list tools/resources: {e}")
    
    asyncio.run(main())
