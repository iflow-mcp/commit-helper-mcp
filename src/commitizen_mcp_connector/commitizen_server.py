"""
Commitizen MCP Server

FastMCP server that exposes Commitizen functionality through MCP tools and resources.
"""

import logging
from typing import Dict, List, Any, Optional
import json

from mcp.server.fastmcp import FastMCP, Context
from commitizen.exceptions import CommitizenException

from .commitizen_service import CommitzenService


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastMCP server
mcp = FastMCP("Commitizen MCP Connector")

# Initialize global service instance
try:
    service = CommitzenService()
    logger.info("CommitzenService initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize CommitzenService: {e}")
    raise


@mcp.tool()
def generate_commit_message(
    type: str,
    subject: str,
    body: Optional[str] = None,
    scope: Optional[str] = None,
    breaking: Optional[bool] = False,
    footer: Optional[str] = None
) -> Dict[str, Any]:
    """
    Generate a commit message with validation using provided parameters.
    
    Args:
        type: The commit type (e.g., 'feat', 'fix', 'docs')
        subject: The commit subject/description
        body: Optional commit body with detailed description
        scope: Optional scope of the change
        breaking: Whether this is a breaking change
        footer: Optional footer (e.g., issue references)
    
    Returns:
        Dict containing the generated message and validation status
    """
    try:
        # Build answers dictionary with all fields (adapter will handle mapping)
        answers = {
            'type': type,
            'prefix': type,  # Some plugins expect 'prefix'
            'subject': subject,
            'body': body or '',
            'scope': scope or '',
            'breaking': breaking or False,
            'is_breaking_change': breaking or False,  # Some plugins expect this name
            'footer': footer or ''
        }
            
        # Generate the message
        message = service.generate_message(answers)
        
        # Validate the generated message
        is_valid = service.validate_message(message)
        
        return {
            "message": message,
            "is_valid": is_valid,
            "parameters": {
                "type": type,
                "subject": subject,
                "body": body,
                "scope": scope,
                "breaking": breaking,
                "footer": footer
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to generate commit message: {e}")
        return {
            "error": str(e),
            "message": None,
            "is_valid": False,
            "parameters": {
                "type": type,
                "subject": subject,
                "body": body,
                "scope": scope,
                "breaking": breaking,
                "footer": footer
            }
        }


@mcp.tool()
def create_commit_message(answers_dict: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate a commit message from a complete answers dictionary.
    
    Args:
        answers_dict: Dictionary containing all answers to commit questions
    
    Returns:
        Dict containing the generated message and validation status
    """
    try:
        # Generate the message using the service
        message = service.generate_message(answers_dict)
        
        # Validate the generated message
        is_valid = service.validate_message(message)
        
        return {
            "message": message,
            "is_valid": is_valid,
            "answers": answers_dict
        }
        
    except Exception as e:
        logger.error(f"Failed to create commit message: {e}")
        return {
            "error": str(e),
            "message": None,
            "is_valid": False
        }


@mcp.tool()
def validate_commit_message(message: str) -> Dict[str, Any]:
    """
    Validate an existing commit message against the current plugin's rules.
    
    Args:
        message: The commit message to validate
    
    Returns:
        Dict containing validation result and details
    """
    try:
        is_valid = service.validate_message(message)
        
        # Get additional info for context
        info = service.get_info()
        pattern = info.get('pattern')
        
        return {
            "is_valid": is_valid,
            "message": message,
            "pattern": pattern,
            "plugin": info.get('plugin_name')
        }
        
    except Exception as e:
        logger.error(f"Failed to validate commit message: {e}")
        return {
            "error": str(e),
            "is_valid": False,
            "message": message
        }


@mcp.tool()
def get_commit_types() -> Dict[str, Any]:
    """
    Get list of available commit types from the current plugin.
    
    Returns:
        Dict containing available commit types and their descriptions
    """
    try:
        commit_types = service.get_commit_types()
        
        return {
            "commit_types": commit_types,
            "count": len(commit_types),
            "plugin": service.get_info().get('plugin_name')
        }
        
    except Exception as e:
        logger.error(f"Failed to get commit types: {e}")
        return {
            "error": str(e),
            "commit_types": [],
            "count": 0
        }


@mcp.tool()
def get_commit_questions() -> Dict[str, Any]:
    """
    Get interactive questions for commit message generation.
    
    Returns:
        Dict containing the questions and metadata
    """
    try:
        questions = service.get_questions()
        
        return {
            "questions": questions,
            "count": len(questions),
            "plugin": service.get_info().get('plugin_name')
        }
        
    except Exception as e:
        logger.error(f"Failed to get commit questions: {e}")
        return {
            "error": str(e),
            "questions": [],
            "count": 0
        }


@mcp.resource("commitizen://config")
def get_config_resource() -> str:
    """
    Get current Commitizen configuration as a resource.
    
    Returns:
        String representation of the current configuration
    """
    try:
        info = service.get_info()
        config_data = {
            "plugin": info.get('plugin_name'),
            "config": info.get('config', {}),
            "capabilities": info.get('capabilities', {}),
            "pattern": info.get('pattern')
        }
        
        return json.dumps(config_data, indent=2)
        
    except Exception as e:
        logger.error(f"Failed to get config resource: {e}")
        return json.dumps({"error": str(e)}, indent=2)


@mcp.resource("commitizen://schema")
def get_schema_resource() -> str:
    """
    Get commit message schema as a resource.
    
    Returns:
        String representation of the commit message schema
    """
    try:
        schema = service.get_schema()
        
        return json.dumps(schema, indent=2)
        
    except Exception as e:
        logger.error(f"Failed to get schema resource: {e}")
        return json.dumps({"error": str(e)}, indent=2)


@mcp.resource("commitizen://example")
def get_example_resource() -> str:
    """
    Get example commit message as a resource.
    
    Returns:
        String containing an example commit message
    """
    try:
        example = service.get_example()
        
        # Format as a nice text resource
        info = service.get_info()
        plugin_name = info.get('plugin_name', 'Unknown')
        
        return f"""Example Commit Message ({plugin_name} plugin):

{example}

This example demonstrates the expected format for commit messages
using the current Commitizen plugin configuration.
"""
        
    except Exception as e:
        logger.error(f"Failed to get example resource: {e}")
        return f"Error retrieving example: {str(e)}"


# Add a health check tool for debugging
@mcp.tool()
def health_check() -> Dict[str, Any]:
    """
    Check the health and status of the Commitizen service.
    
    Returns:
        Dict containing service health information
    """
    try:
        info = service.get_info()
        
        return {
            "status": "healthy",
            "service_info": info,
            "timestamp": str(__import__('datetime').datetime.now())
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": str(__import__('datetime').datetime.now())
        }


# Add a refresh configuration tool
@mcp.tool()
def refresh_configuration() -> Dict[str, Any]:
    """
    Refresh the Commitizen configuration and reinitialize the service.
    
    Returns:
        Dict containing refresh status and new configuration info
    """
    try:
        service.refresh_config()
        info = service.get_info()
        
        return {
            "status": "refreshed",
            "new_config": info,
            "timestamp": str(__import__('datetime').datetime.now())
        }
        
    except Exception as e:
        logger.error(f"Failed to refresh configuration: {e}")
        return {
            "status": "failed",
            "error": str(e),
            "timestamp": str(__import__('datetime').datetime.now())
        }


if __name__ == "__main__":
    # This allows the server to be run directly for testing
    import asyncio
    
    async def main():
        logger.info("Starting Commitizen MCP Server...")
        logger.info("Server initialized successfully")
        
        # List available tools and resources (if accessible)
        try:
            tools = getattr(mcp, '_tools', {})
            resources = getattr(mcp, '_resources', {})
            
            logger.info(f"Server has {len(tools)} tools and {len(resources)} resources")
            
            if tools:
                logger.info("Available tools:")
                for tool_name in tools.keys():
                    logger.info(f"  - {tool_name}")
            
            if resources:
                logger.info("Available resources:")
                for resource_pattern in resources.keys():
                    logger.info(f"  - {resource_pattern}")
        except Exception as e:
            logger.info(f"Could not list tools/resources: {e}")
    
    asyncio.run(main())
