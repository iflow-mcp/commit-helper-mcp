"""
Message Tools

MCP tools for commit message generation and validation.
"""

import logging
from typing import Dict, List, Any, Optional
from .base_server import mcp, service

logger = logging.getLogger(__name__)


@mcp.tool()
def generate_commit_message(
    type: str,
    subject: str,
    body: Optional[str] = None,
    scope: Optional[str] = None,
    breaking: Optional[bool] = False,
    footer: Optional[str] = None,
    include_git_preview: bool = False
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
        include_git_preview: Whether to include git preview in response
    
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
        
        result = {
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
        
        # Add git preview if requested and available
        if include_git_preview and service.git_enabled:
            try:
                # Import preview function from git_tools
                from .git_tools import preview_git_commit
                # Use the current service's repository path for preview
                repo_path = str(service.git_service.repo_path) if service.git_service else None
                if repo_path:
                    git_preview = preview_git_commit(message, repo_path)
                    result["git_preview"] = git_preview
                else:
                    result["git_preview_error"] = "No repository path available for git preview"
            except Exception as e:
                logger.warning(f"Failed to include git preview: {e}")
                result["git_preview_error"] = str(e)
        elif include_git_preview and not service.git_enabled:
            result["git_preview_error"] = "Git operations not available - not in a git repository"
        
        return result
        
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
