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

# Initialize global service instance with environment variable support
try:
    service = CommitzenService()  # Will check COMMITIZEN_REPO_PATH automatically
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


@mcp.tool()
def get_git_implementation_info() -> Dict[str, Any]:
    """
    Get information about the current git implementation and available features.
    
    Returns:
        Dict containing:
        - git_enabled: Whether git operations are available
        - implementation: Current git implementation ("GitPython")
        - enhanced_features: Whether enhanced features are available
        - features: Dict of available feature flags
    """
    try:
        return service.get_git_implementation_info()
    except Exception as e:
        logger.error(f"Failed to get git implementation info: {e}")
        return {
            "error": str(e),
            "git_enabled": False,
            "implementation": None,
            "enhanced_features": False
        }


@mcp.tool()
def get_enhanced_git_status(repo_path: str) -> Dict[str, Any]:
    """
    Get enhanced git repository status with detailed information.
    
    Uses GitPython features when available for richer information:
    - Detailed file status (staged, unstaged, untracked)
    - Recent commit history with statistics
    - Repository analytics (total commits, branches, tags)
    - Current branch and HEAD information
    
    Args:
        repo_path: Path to git repository
        
    Returns:
        Dict containing enhanced repository status
    """
    try:
        # Initialize service with specific repository
        try:
            target_service = CommitzenService(repo_path=repo_path)
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to initialize service for repository '{repo_path}': {e}",
                "repository_path": repo_path
            }
        
        if not target_service.git_enabled:
            return {
                "success": False,
                "error": "Git operations not available - not in a git repository",
                "repository_path": repo_path
            }
        
        status = target_service.get_repository_status()
        
        if "error" in status:
            return {
                "success": False,
                "error": status["error"],
                "repository_path": repo_path
            }
        
        status["enhanced_features_used"] = True
        status["implementation"] = target_service.git_implementation
        
        return {
            "success": True,
            "repository_status": status,
            "repository_path": repo_path
        }
    except Exception as e:
        logger.error(f"Failed to get enhanced git status: {e}")
        return {
            "success": False,
            "error": str(e),
            "repository_path": repo_path
        }


# Git Operations MCP Tools

@mcp.tool()
def get_git_status(repo_path: str) -> Dict[str, Any]:
    """
    Get current git repository status and staged files.
    
    Args:
        repo_path: Path to git repository
    
    Returns:
        Dict containing:
        - git_enabled: Whether git operations are available
        - staged_files: List of staged file paths
        - staged_count: Number of staged files
        - repository_path: Path to git repository
        - repository_status: Additional status information
    """
    try:
        # Initialize service for the specified repository
        try:
            target_service = CommitzenService(repo_path=repo_path)
        except Exception as e:
            return {
                "git_enabled": False,
                "error": f"Failed to initialize service for repository '{repo_path}': {e}",
                "staged_files": [],
                "staged_count": 0,
                "repository_path": repo_path
            }
        
        if not target_service.git_enabled:
            return {
                "git_enabled": False,
                "error": "Git operations not available - not in a git repository",
                "staged_files": [],
                "staged_count": 0,
                "repository_path": repo_path
            }
        
        status = target_service.get_repository_status()
        
        return {
            "git_enabled": True,
            "staged_files": status.get("staged_files", []),
            "staged_count": status.get("staged_files_count", 0),
            "repository_path": status.get("repository_path"),
            "staging_clean": status.get("staging_clean", True),
            "repository_status": status
        }
        
    except Exception as e:
        logger.error(f"Failed to get git status: {e}")
        return {
            "git_enabled": False,
            "error": str(e),
            "staged_files": [],
            "staged_count": 0,
            "repository_path": repo_path
        }


@mcp.tool()
def preview_git_commit(
    message: str,
    repo_path: str,
    stage_all: bool = False,
    sign_off: bool = True
) -> Dict[str, Any]:
    """
    Preview git commit operation without executing (dry-run mode).
    
    Args:
        message: Commit message to preview
        repo_path: Path to git repository
        stage_all: Whether to stage all changes before commit (not implemented yet)
        sign_off: Whether to add sign-off to commit (default: True)
        
    Returns:
        Dict containing:
        - message: The commit message
        - is_valid: Whether message passes validation
        - files_to_commit: List of files that would be committed
        - dry_run: Always True for this tool
        - repository_status: Current repository state
    """
    try:
        # Initialize service for the specified repository
        try:
            target_service = CommitzenService(repo_path=repo_path)
        except Exception as e:
            return {
                "git_enabled": False,
                "error": f"Failed to initialize service for repository '{repo_path}': {e}",
                "message": message,
                "dry_run": True,
                "repository_path": repo_path
            }
        
        if not target_service.git_enabled:
            return {
                "git_enabled": False,
                "error": "Git operations not available - not in a git repository",
                "message": message,
                "dry_run": True,
                "repository_path": repo_path
            }
        
        # Get preview from service
        preview_result = target_service.preview_commit_operation(message, sign_off=sign_off)
        
        if "error" in preview_result:
            return {
                "git_enabled": True,
                "error": preview_result["error"],
                "message": message,
                "dry_run": True,
                "repository_path": repo_path
            }
        
        git_preview = preview_result.get("git_preview", {})
        
        return {
            "git_enabled": True,
            "message": message,
            "is_valid": preview_result.get("is_valid", False),
            "files_to_commit": git_preview.get("staged_files", []),
            "staged_files_count": git_preview.get("staged_files_count", 0),
            "would_execute": git_preview.get("would_execute", False),
            "dry_run": True,
            "repository_status": git_preview,
            "repository_path": git_preview.get("repository_path")
        }
        
    except Exception as e:
        logger.error(f"Failed to preview git commit: {e}")
        return {
            "git_enabled": False,
            "error": str(e),
            "message": message,
            "dry_run": True,
            "repository_path": repo_path
        }


@mcp.tool()
def execute_git_commit(
    message: str,
    repo_path: str,
    stage_all: bool = False,
    sign_off: bool = True,
    force_execute: bool = False
) -> Dict[str, Any]:
    """
    Execute actual git commit with safety checks and user approval.
    
    SAFETY: Requires force_execute=True to perform actual commit.
    
    Args:
        message: Commit message to use
        repo_path: Path to git repository
        stage_all: Whether to stage all changes before commit (not implemented yet)
        sign_off: Whether to add sign-off to commit (default: True)
        force_execute: Must be True to execute actual commit (safety flag)
        
    Returns:
        Dict containing:
        - success: Whether commit was successful
        - message: The commit message used
        - executed: Whether commit was actually executed
        - error: Error message (if failed)
        - dry_run: False if actually executed, True if preview only
    """
    try:
        # Initialize service for the specified repository
        try:
            target_service = CommitzenService(repo_path=repo_path)
        except Exception as e:
            return {
                "git_enabled": False,
                "error": f"Failed to initialize service for repository '{repo_path}': {e}",
                "success": False,
                "executed": False,
                "message": message,
                "repository_path": repo_path
            }
        
        if not target_service.git_enabled:
            return {
                "git_enabled": False,
                "error": "Git operations not available - not in a git repository",
                "success": False,
                "executed": False,
                "message": message,
                "repository_path": repo_path
            }
        
        # Execute commit with safety checks
        result = target_service.execute_commit_operation(
            message=message,
            force_execute=force_execute,
            sign_off=sign_off
        )
        
        # Add dry_run flag based on execution
        result["dry_run"] = not result.get("executed", False)
        result["git_enabled"] = True
        result["repository_path"] = repo_path
        
        return result
        
    except Exception as e:
        logger.error(f"Failed to execute git commit: {e}")
        return {
            "git_enabled": False,
            "error": str(e),
            "success": False,
            "executed": False,
            "message": message,
            "dry_run": True,
            "repository_path": repo_path
        }


@mcp.tool()
def generate_and_commit(
    type: str,
    subject: str,
    repo_path: str,
    body: Optional[str] = None,
    scope: Optional[str] = None,
    breaking: Optional[bool] = False,
    footer: Optional[str] = None,
    stage_all: bool = True,
    sign_off: bool = True,
    preview_only: bool = True
) -> Dict[str, Any]:
    """
    Generate commit message and optionally execute commit in one step.
    
    Combines message generation with git operations for streamlined workflow.
    
    Args:
        type: Commit type (feat, fix, docs, etc.)
        subject: Commit subject/description
        repo_path: Path to git repository
        body: Optional detailed description
        scope: Optional scope of changes
        breaking: Whether this is a breaking change
        footer: Optional footer (e.g., issue references)
        stage_all: Whether to stage all changes (not implemented yet)
        sign_off: Whether to add sign-off to commit (default: True)
        preview_only: If True, only preview (default for safety)
        
    Returns:
        Dict containing:
        - message: Generated commit message
        - is_valid: Whether message is valid
        - git_preview: Preview of git operation (if preview_only=True)
        - commit_result: Commit execution result (if preview_only=False)
    """
    try:
        # First generate the commit message
        message_result = generate_commit_message(
            type=type,
            subject=subject,
            body=body,
            scope=scope,
            breaking=breaking,
            footer=footer
        )
        
        if "error" in message_result:
            return {
                "error": f"Message generation failed: {message_result['error']}",
                "message": None,
                "is_valid": False,
                "preview_only": preview_only
            }
        
        generated_message = message_result["message"]
        is_valid = message_result["is_valid"]
        
        if not is_valid:
            return {
                "error": "Generated message failed validation",
                "message": generated_message,
                "is_valid": False,
                "preview_only": preview_only
            }
        
        # Now handle git operations using the provided repo_path
        if preview_only:
            # Get git preview using provided repository path
            git_preview = preview_git_commit(generated_message, repo_path)
            return {
                "message": generated_message,
                "is_valid": is_valid,
                "git_enabled": git_preview.get("git_enabled", False),
                "git_preview": git_preview,
                "preview_only": True,
                "repository_path": repo_path
            }
        else:
            # Execute the commit using provided repository path
            commit_result = execute_git_commit(
                message=generated_message,
                repo_path=repo_path,
                sign_off=sign_off,
                force_execute=True  # Since user explicitly set preview_only=False
            )
            return {
                "message": generated_message,
                "is_valid": is_valid,
                "git_enabled": commit_result.get("git_enabled", False),
                "commit_result": commit_result,
                "preview_only": False,
                "repository_path": repo_path
            }
        
    except Exception as e:
        logger.error(f"Failed to generate and commit: {e}")
        return {
            "error": str(e),
            "message": None,
            "is_valid": False,
            "git_enabled": service.git_enabled,
            "preview_only": preview_only
        }


@mcp.tool()
def validate_commit_readiness(repo_path: str) -> Dict[str, Any]:
    """
    Comprehensive validation of repository readiness for commit.
    
    Args:
        repo_path: Path to git repository
    
    Returns:
        Dict containing:
        - ready_to_commit: Boolean overall readiness
        - checks: Dict of individual validation checks
        - recommendations: List of actions to take before commit
    """
    try:
        # Initialize service for the specified repository
        try:
            target_service = CommitzenService(repo_path=repo_path)
        except Exception as e:
            return {
                "ready_to_commit": False,
                "git_enabled": False,
                "error": f"Failed to initialize service for repository '{repo_path}': {e}",
                "checks": {},
                "recommendations": ["Check git repository path and configuration"],
                "repository_path": repo_path
            }
        
        if not target_service.git_enabled:
            return {
                "ready_to_commit": False,
                "git_enabled": False,
                "error": "Git operations not available - not in a git repository",
                "checks": {},
                "recommendations": ["Initialize git repository or run from within a git repository"],
                "repository_path": repo_path
            }
        
        # Get repository status
        status = target_service.get_repository_status()
        
        if "error" in status:
            return {
                "ready_to_commit": False,
                "git_enabled": True,
                "error": status["error"],
                "checks": {},
                "recommendations": ["Check git repository status"],
                "repository_path": repo_path
            }
        
        # Perform readiness checks
        checks = {
            "is_git_repository": status.get("is_git_repository", False),
            "has_staged_files": not status.get("staging_clean", True),
            "staged_files_count": status.get("staged_files_count", 0)
        }
        
        # Determine overall readiness
        ready_to_commit = (
            checks["is_git_repository"] and 
            checks["has_staged_files"] and 
            checks["staged_files_count"] > 0
        )
        
        # Generate recommendations
        recommendations = []
        if not checks["is_git_repository"]:
            recommendations.append("Initialize git repository")
        if not checks["has_staged_files"]:
            recommendations.append("Stage files for commit using 'git add'")
        if checks["staged_files_count"] == 0:
            recommendations.append("Add files to staging area before committing")
        
        if ready_to_commit:
            recommendations.append("Repository is ready for commit")
        
        return {
            "ready_to_commit": ready_to_commit,
            "git_enabled": True,
            "checks": checks,
            "recommendations": recommendations,
            "repository_status": status,
            "repository_path": repo_path
        }
        
    except Exception as e:
        logger.error(f"Failed to validate commit readiness: {e}")
        return {
            "ready_to_commit": False,
            "git_enabled": False,
            "error": str(e),
            "checks": {},
            "recommendations": ["Check git repository configuration"],
            "repository_path": repo_path
        }


@mcp.tool()
def stage_files_and_commit(
    files: List[str],
    message: str,
    repo_path: str,
    sign_off: bool = True,
    dry_run: bool = True
) -> Dict[str, Any]:
    """
    Stage specific files and commit with provided message.
    
    Useful for selective commits of specific files.
    
    Args:
        files: List of file paths to stage
        message: Commit message to use
        repo_path: Path to git repository
        sign_off: Whether to add sign-off to commit (default: True)
        dry_run: Preview only (default True for safety)
        
    Returns:
        Dict containing staging and commit results
    """
    try:
        # Initialize service for the specified repository
        try:
            target_service = CommitzenService(repo_path=repo_path)
        except Exception as e:
            return {
                "git_enabled": False,
                "error": f"Failed to initialize service for repository '{repo_path}': {e}",
                "success": False,
                "files": files,
                "message": message,
                "dry_run": dry_run,
                "repository_path": repo_path
            }
        
        if not target_service.git_enabled:
            return {
                "git_enabled": False,
                "error": "Git operations not available - not in a git repository",
                "success": False,
                "files": files,
                "message": message,
                "dry_run": dry_run,
                "repository_path": repo_path
            }
        
        # Validate message format first
        is_valid = target_service.validate_message(message)
        if not is_valid:
            return {
                "error": "Invalid commit message format",
                "success": False,
                "files": files,
                "message": message,
                "is_valid": False,
                "dry_run": dry_run,
                "git_enabled": True,
                "repository_path": repo_path
            }
        
        if dry_run:
            # Preview mode - don't actually stage or commit
            return {
                "success": True,
                "files": files,
                "message": message,
                "is_valid": is_valid,
                "dry_run": True,
                "git_enabled": True,
                "repository_path": repo_path,
                "preview": {
                    "would_stage": files,
                    "would_commit": True,
                    "commit_message": message
                }
            }
        else:
            # Actually stage files and commit
            if not target_service.git_service:
                return {
                    "error": "Git service not available",
                    "success": False,
                    "files": files,
                    "message": message,
                    "dry_run": dry_run,
                    "git_enabled": True,
                    "repository_path": repo_path
                }
            
            # Stage the files
            stage_result = target_service.git_service.add_files(*files, force_execute=True)
            
            if not stage_result.get("success", False):
                return {
                    "error": f"Failed to stage files: {stage_result.get('error', 'Unknown error')}",
                    "success": False,
                    "files": files,
                    "message": message,
                    "dry_run": dry_run,
                    "git_enabled": True,
                    "repository_path": repo_path,
                    "stage_result": stage_result
                }
            
            # Now commit the staged files
            commit_result = target_service.execute_commit_operation(
                message=message,
                force_execute=True,
                sign_off=sign_off
            )
            
            return {
                "success": commit_result.get("success", False),
                "files": files,
                "message": message,
                "is_valid": is_valid,
                "dry_run": False,
                "git_enabled": True,
                "repository_path": repo_path,
                "stage_result": stage_result,
                "commit_result": commit_result
            }
        
    except Exception as e:
        logger.error(f"Failed to stage files and commit: {e}")
        return {
            "error": str(e),
            "success": False,
            "files": files,
            "message": message,
            "dry_run": dry_run,
            "git_enabled": False,
            "repository_path": repo_path
        }


@mcp.tool()
def commit_workflow_step(
    workflow_data: Dict[str, Any],
    step: str = "generate"
) -> Dict[str, Any]:
    """
    Multi-step commit workflow with state management.
    
    Args:
        workflow_data: Workflow state data
        step: Current step ("generate" | "preview" | "approve" | "execute")
        
    Returns:
        Dict with workflow state and next step information
    """
    try:
        if step == "generate":
            # Generate commit message from parameters
            required_params = ["type", "subject"]
            for param in required_params:
                if param not in workflow_data:
                    return {
                        "error": f"Missing required parameter: {param}",
                        "step": step,
                        "workflow_data": workflow_data,
                        "next_step": None
                    }
            
            message_result = generate_commit_message(
                type=workflow_data["type"],
                subject=workflow_data["subject"],
                body=workflow_data.get("body"),
                scope=workflow_data.get("scope"),
                breaking=workflow_data.get("breaking", False),
                footer=workflow_data.get("footer")
            )
            
            if "error" in message_result:
                return {
                    "error": f"Message generation failed: {message_result['error']}",
                    "step": step,
                    "workflow_data": workflow_data,
                    "next_step": None
                }
            
            # Update workflow data with generated message
            updated_workflow = workflow_data.copy()
            updated_workflow["generated_message"] = message_result["message"]
            updated_workflow["is_valid"] = message_result["is_valid"]
            
            return {
                "success": True,
                "step": step,
                "workflow_data": updated_workflow,
                "next_step": "preview",
                "result": message_result
            }
        
        elif step == "preview":
            # Show commit preview with git status
            if "generated_message" not in workflow_data:
                return {
                    "error": "No generated message found in workflow data",
                    "step": step,
                    "workflow_data": workflow_data,
                    "next_step": None
                }
            
            # Get repository path from workflow data or use current service
            repo_path = workflow_data.get("repo_path")
            if not repo_path and service.git_service:
                repo_path = str(service.git_service.repo_path)
            
            if not repo_path:
                return {
                    "error": "No repository path available for preview",
                    "step": step,
                    "workflow_data": workflow_data,
                    "next_step": None
                }
            
            preview_result = preview_git_commit(workflow_data["generated_message"], repo_path)
            
            # Update workflow data with preview
            updated_workflow = workflow_data.copy()
            updated_workflow["preview_result"] = preview_result
            updated_workflow["repo_path"] = repo_path  # Store for later steps
            
            return {
                "success": True,
                "step": step,
                "workflow_data": updated_workflow,
                "next_step": "approve",
                "result": preview_result
            }
        
        elif step == "approve":
            # Validate approval and prepare execution
            if "generated_message" not in workflow_data:
                return {
                    "error": "No generated message found in workflow data",
                    "step": step,
                    "workflow_data": workflow_data,
                    "next_step": None
                }
            
            # Check if user has explicitly approved
            user_approved = workflow_data.get("user_approved", False)
            if not user_approved:
                return {
                    "error": "User approval required before execution",
                    "step": step,
                    "workflow_data": workflow_data,
                    "next_step": "execute",
                    "approval_required": True,
                    "message": "Set 'user_approved': true in workflow_data to proceed"
                }
            
            # Validate readiness - get repo_path from workflow data
            repo_path = workflow_data.get("repo_path")
            if not repo_path and service.git_service:
                repo_path = str(service.git_service.repo_path)
            
            if not repo_path:
                return {
                    "error": "No repository path available for readiness validation",
                    "step": step,
                    "workflow_data": workflow_data,
                    "next_step": None
                }
            
            readiness = validate_commit_readiness(repo_path)
            
            updated_workflow = workflow_data.copy()
            updated_workflow["readiness_check"] = readiness
            updated_workflow["ready_for_execution"] = readiness.get("ready_to_commit", False)
            
            return {
                "success": True,
                "step": step,
                "workflow_data": updated_workflow,
                "next_step": "execute" if readiness.get("ready_to_commit", False) else None,
                "result": readiness
            }
        
        elif step == "execute":
            # Perform actual commit with all safety checks
            if "generated_message" not in workflow_data:
                return {
                    "error": "No generated message found in workflow data",
                    "step": step,
                    "workflow_data": workflow_data,
                    "next_step": None
                }
            
            if not workflow_data.get("user_approved", False):
                return {
                    "error": "User approval required for execution",
                    "step": step,
                    "workflow_data": workflow_data,
                    "next_step": None
                }
            
            # Execute the commit
            repo_path = workflow_data.get("repo_path")
            if not repo_path and service.git_service:
                repo_path = str(service.git_service.repo_path)
            
            if not repo_path:
                return {
                    "error": "No repository path available for commit execution",
                    "step": step,
                    "workflow_data": workflow_data,
                    "next_step": None
                }
            
            commit_result = execute_git_commit(
                message=workflow_data["generated_message"],
                repo_path=repo_path,
                sign_off=workflow_data.get("sign_off", True),  # Default to True for signoff
                force_execute=True
            )
            
            updated_workflow = workflow_data.copy()
            updated_workflow["commit_result"] = commit_result
            updated_workflow["completed"] = commit_result.get("success", False)
            
            return {
                "success": commit_result.get("success", False),
                "step": step,
                "workflow_data": updated_workflow,
                "next_step": None,
                "result": commit_result,
                "workflow_completed": True
            }
        
        else:
            return {
                "error": f"Unknown workflow step: {step}",
                "step": step,
                "workflow_data": workflow_data,
                "next_step": None,
                "valid_steps": ["generate", "preview", "approve", "execute"]
            }
        
    except Exception as e:
        logger.error(f"Failed to execute workflow step: {e}")
        return {
            "error": str(e),
            "step": step,
            "workflow_data": workflow_data,
            "next_step": None
        }


# Enhanced MCP Tools with GitPython Features

@mcp.tool()
def analyze_repository_health(repo_path: str) -> Dict[str, Any]:
    """
    Comprehensive repository health analysis using GitPython features.
    
    Provides detailed analysis including:
    - Repository statistics and metrics
    - Commit frequency analysis
    - Branch and tag information
    - File change patterns
    - Author contribution analysis
    
    Args:
        repo_path: Path to git repository
        
    Returns:
        Dict containing comprehensive repository analysis
    """
    try:
        # Initialize service for the specified repository
        try:
            target_service = CommitzenService(repo_path=repo_path)
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to initialize service for repository '{repo_path}': {e}",
                "repository_path": repo_path
            }
        
        if not target_service.git_enabled:
            return {
                "success": False,
                "error": "Enhanced features not available - GitPython required",
                "fallback_available": True,
                "repository_path": repo_path
            }
        
        # Get enhanced repository analysis
        status = target_service.get_repository_status()
        
        if "error" in status:
            return {
                "success": False,
                "error": status["error"],
                "repository_path": repo_path
            }
        
        # Analyze commit patterns (last 30 commits)
        recent_commits = target_service.git_service.get_commits(max_count=30)
        
        # Calculate commit frequency
        commit_dates = [commit["committed_date"][:10] for commit in recent_commits]
        unique_dates = list(set(commit_dates))
        commits_per_day = len(recent_commits) / max(len(unique_dates), 1)
        
        # Analyze authors
        authors = {}
        for commit in recent_commits:
            author = commit["author_name"]
            if author not in authors:
                authors[author] = {"commits": 0, "insertions": 0, "deletions": 0}
            authors[author]["commits"] += 1
            authors[author]["insertions"] += commit["stats"]["insertions"]
            authors[author]["deletions"] += commit["stats"]["deletions"]
        
        # Calculate repository health score
        health_score = min(100, max(0, 
            (status["repository_stats"]["total_commits"] / 10) * 20 +  # Commit history
            (len(authors) / 3) * 20 +  # Author diversity
            (commits_per_day * 10) * 20 +  # Activity level
            (40 if status["staged_files_count"] == 0 else 20)  # Clean state
        ))
        
        return {
            "success": True,
            "repository_path": repo_path,
            "implementation": target_service.git_implementation,
            "health_analysis": {
                "overall_score": round(health_score, 1),
                "commit_frequency": {
                    "commits_per_day": round(commits_per_day, 2),
                    "total_commits": status["repository_stats"]["total_commits"],
                    "recent_activity": len(recent_commits)
                },
                "author_analysis": {
                    "total_authors": len(authors),
                    "top_contributors": sorted(
                        authors.items(), 
                        key=lambda x: x[1]["commits"], 
                        reverse=True
                    )[:5]
                },
                "repository_structure": {
                    "total_branches": status["repository_stats"]["total_branches"],
                    "total_tags": status["repository_stats"]["total_tags"],
                    "current_branch": status["current_branch"]
                },
                "working_directory": {
                    "staged_files": status["staged_files_count"],
                    "unstaged_files": status["unstaged_files_count"],
                    "untracked_files": status["untracked_files_count"],
                    "is_clean": status["staging_clean"] and 
                               status["unstaged_files_count"] == 0 and 
                               status["untracked_files_count"] == 0
                }
            }
        }
    except Exception as e:
        logger.error(f"Failed to analyze repository health: {e}")
        return {
            "success": False,
            "error": str(e),
            "repository_path": repo_path
        }


@mcp.tool()
def get_detailed_diff_analysis(
    repo_path: str,
    compare_with: str = "HEAD",
    include_content: bool = False
) -> Dict[str, Any]:
    """
    Get detailed diff analysis between working directory and specified commit.
    
    Uses GitPython to provide:
    - File-by-file change analysis
    - Line-level insertion/deletion counts
    - Change type classification (added, modified, deleted, renamed)
    - Binary file detection
    - Optional diff content inclusion
    
    Args:
        repo_path: Path to git repository
        compare_with: Commit/branch to compare with (default: HEAD)
        include_content: Whether to include actual diff content
        
    Returns:
        Dict containing detailed diff analysis
    """
    try:
        # Initialize service for the specified repository
        try:
            target_service = CommitzenService(repo_path=repo_path)
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to initialize service for repository '{repo_path}': {e}",
                "repository_path": repo_path
            }
        
        if not target_service.git_enabled:
            return {
                "success": False,
                "error": "Enhanced diff analysis requires GitPython",
                "fallback_available": False,
                "repository_path": repo_path
            }
        
        # Get staged and unstaged diffs
        repo = target_service.git_service.repo
        staged_diff = repo.index.diff(compare_with)
        unstaged_diff = repo.index.diff(None)
        
        def analyze_diff_items(diff_items, diff_type):
            analysis = []
            total_insertions = 0
            total_deletions = 0
            
            for item in diff_items:
                try:
                    # Get diff statistics
                    if item.diff:
                        diff_text = item.diff.decode('utf-8', errors='ignore')
                        insertions = diff_text.count('\n+') - diff_text.count('\n+++')
                        deletions = diff_text.count('\n-') - diff_text.count('\n---')
                    else:
                        insertions = deletions = 0
                    
                    file_analysis = {
                        "file": item.a_path or item.b_path,
                        "change_type": item.change_type,
                        "insertions": max(0, insertions),
                        "deletions": max(0, deletions),
                        "is_binary": item.diff == b'',
                        "old_file": item.a_path,
                        "new_file": item.b_path,
                        "diff_type": diff_type
                    }
                    
                    if include_content and not file_analysis["is_binary"]:
                        file_analysis["diff_content"] = diff_text
                    
                    analysis.append(file_analysis)
                    total_insertions += max(0, insertions)
                    total_deletions += max(0, deletions)
                    
                except Exception as e:
                    logger.warning(f"Could not analyze diff for {item.a_path}: {e}")
                    analysis.append({
                        "file": item.a_path or item.b_path,
                        "change_type": item.change_type,
                        "error": str(e),
                        "diff_type": diff_type
                    })
            
            return analysis, total_insertions, total_deletions
        
        staged_analysis, staged_insertions, staged_deletions = analyze_diff_items(staged_diff, "staged")
        unstaged_analysis, unstaged_insertions, unstaged_deletions = analyze_diff_items(unstaged_diff, "unstaged")
        
        return {
            "success": True,
            "repository_path": repo_path,
            "compare_with": compare_with,
            "implementation": target_service.git_implementation,
            "diff_analysis": {
                "staged_changes": {
                    "files": staged_analysis,
                    "file_count": len(staged_analysis),
                    "total_insertions": staged_insertions,
                    "total_deletions": staged_deletions,
                    "total_changes": staged_insertions + staged_deletions
                },
                "unstaged_changes": {
                    "files": unstaged_analysis,
                    "file_count": len(unstaged_analysis),
                    "total_insertions": unstaged_insertions,
                    "total_deletions": unstaged_deletions,
                    "total_changes": unstaged_insertions + unstaged_deletions
                },
                "summary": {
                    "total_files_changed": len(staged_analysis) + len(unstaged_analysis),
                    "total_insertions": staged_insertions + unstaged_insertions,
                    "total_deletions": staged_deletions + unstaged_deletions,
                    "has_staged_changes": len(staged_analysis) > 0,
                    "has_unstaged_changes": len(unstaged_analysis) > 0
                }
            }
        }
    except Exception as e:
        logger.error(f"Failed to get detailed diff analysis: {e}")
        return {
            "success": False,
            "error": str(e),
            "repository_path": repo_path
        }


@mcp.tool()
def get_branch_analysis(repo_path: str) -> Dict[str, Any]:
    """
    Get comprehensive branch analysis using GitPython.
    
    Provides information about:
    - All local and remote branches
    - Branch relationships and merging status
    - Commit counts per branch
    - Last activity per branch
    
    Args:
        repo_path: Path to git repository
        
    Returns:
        Dict containing branch analysis
    """
    try:
        # Initialize service for the specified repository
        try:
            target_service = CommitzenService(repo_path=repo_path)
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to initialize service for repository '{repo_path}': {e}",
                "repository_path": repo_path
            }
        
        if not target_service.git_enabled:
            return {
                "success": False,
                "error": "Branch analysis requires GitPython",
                "fallback_available": False,
                "repository_path": repo_path
            }
        
        repo = target_service.git_service.repo
        
        # Analyze local branches
        local_branches = []
        for branch in repo.branches:
            try:
                last_commit = branch.commit
                commit_count = sum(1 for _ in repo.iter_commits(branch))
                
                local_branches.append({
                    "name": branch.name,
                    "is_current": branch == repo.active_branch,
                    "last_commit": {
                        "sha": last_commit.hexsha[:8],
                        "message": last_commit.summary,
                        "author": last_commit.author.name,
                        "date": last_commit.committed_datetime.isoformat()
                    },
                    "commit_count": commit_count
                })
            except Exception as e:
                logger.warning(f"Could not analyze branch {branch.name}: {e}")
        
        # Analyze remote branches
        remote_branches = []
        try:
            for remote in repo.remotes:
                for ref in remote.refs:
                    if ref.name.endswith('/HEAD'):
                        continue
                    
                    try:
                        last_commit = ref.commit
                        remote_branches.append({
                            "name": ref.name,
                            "remote": remote.name,
                            "last_commit": {
                                "sha": last_commit.hexsha[:8],
                                "message": last_commit.summary,
                                "author": last_commit.author.name,
                                "date": last_commit.committed_datetime.isoformat()
                            }
                        })
                    except Exception as e:
                        logger.warning(f"Could not analyze remote branch {ref.name}: {e}")
        except Exception as e:
            logger.warning(f"Could not analyze remote branches: {e}")
        
        return {
            "success": True,
            "repository_path": repo_path,
            "implementation": target_service.git_implementation,
            "branch_analysis": {
                "current_branch": repo.active_branch.name if repo.active_branch else "HEAD (detached)",
                "local_branches": {
                    "branches": local_branches,
                    "count": len(local_branches)
                },
                "remote_branches": {
                    "branches": remote_branches,
                    "count": len(remote_branches)
                },
                "summary": {
                    "total_branches": len(local_branches) + len(remote_branches),
                    "local_count": len(local_branches),
                    "remote_count": len(remote_branches)
                }
            }
        }
    except Exception as e:
        logger.error(f"Failed to get branch analysis: {e}")
        return {
            "success": False,
            "error": str(e),
            "repository_path": repo_path
        }


@mcp.tool()
def smart_commit_suggestion(
    repo_path: str,
    analyze_changes: bool = True,
    suggest_type: bool = True,
    suggest_scope: bool = True
) -> Dict[str, Any]:
    """
    Intelligent commit message suggestions based on repository changes.
    
    Uses GitPython to analyze staged changes and suggest:
    - Appropriate commit type based on file patterns
    - Scope based on affected directories/modules
    - Subject line based on change patterns
    
    Args:
        repo_path: Path to git repository
        analyze_changes: Whether to analyze file changes for suggestions
        suggest_type: Whether to suggest commit type
        suggest_scope: Whether to suggest scope
        
    Returns:
        Dict containing intelligent commit suggestions
    """
    try:
        # Initialize service for the specified repository
        try:
            target_service = CommitzenService(repo_path=repo_path)
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to initialize service for repository '{repo_path}': {e}",
                "repository_path": repo_path
            }
        
        # Get current staged files
        status = target_service.get_repository_status()
        
        if "error" in status:
            return {
                "success": False,
                "error": status["error"],
                "repository_path": repo_path
            }
        
        if status["staging_clean"]:
            return {
                "success": False,
                "error": "No staged changes to analyze",
                "suggestions": None,
                "repository_path": repo_path
            }
        
        suggestions = {
            "types": [],
            "scopes": [],
            "subjects": [],
            "analysis": {}
        }
        
        if analyze_changes and target_service.git_enabled:
            # Analyze file patterns for intelligent suggestions
            staged_files = status["staged_files"]
            
            # Analyze file types and patterns
            file_patterns = {
                "docs": [".md", ".rst", ".txt", "README", "CHANGELOG"],
                "tests": ["test_", "_test", ".test.", "/tests/", "/test/"],
                "config": [".json", ".yaml", ".yml", ".toml", ".ini", ".cfg"],
                "frontend": [".js", ".ts", ".jsx", ".tsx", ".vue", ".css", ".scss"],
                "backend": [".py", ".java", ".go", ".rs", ".cpp", ".c"],
                "build": ["Makefile", "setup.py", "pyproject.toml", "package.json", "Dockerfile"],
                "ci": [".github/", ".gitlab-ci", "Jenkinsfile", ".travis"]
            }
            
            detected_patterns = set()
            affected_dirs = set()
            
            for file_path in staged_files:
                # Detect file patterns
                for pattern_type, patterns in file_patterns.items():
                    if any(pattern in file_path for pattern in patterns):
                        detected_patterns.add(pattern_type)
                
                # Extract directory for scope suggestion
                if "/" in file_path:
                    dir_parts = file_path.split("/")
                    if len(dir_parts) > 1:
                        affected_dirs.add(dir_parts[0])
            
            # Suggest commit types based on patterns
            if suggest_type:
                if "docs" in detected_patterns:
                    suggestions["types"].append({"type": "docs", "confidence": 0.9, "reason": "Documentation files modified"})
                if "tests" in detected_patterns:
                    suggestions["types"].append({"type": "test", "confidence": 0.8, "reason": "Test files modified"})
                if "config" in detected_patterns:
                    suggestions["types"].append({"type": "chore", "confidence": 0.7, "reason": "Configuration files modified"})
                if "build" in detected_patterns or "ci" in detected_patterns:
                    suggestions["types"].append({"type": "ci", "confidence": 0.8, "reason": "Build/CI files modified"})
                if "frontend" in detected_patterns or "backend" in detected_patterns:
                    suggestions["types"].append({"type": "feat", "confidence": 0.6, "reason": "Code files modified (likely feature)"})
                    suggestions["types"].append({"type": "fix", "confidence": 0.5, "reason": "Code files modified (possibly fix)"})
            
            # Suggest scopes based on affected directories
            if suggest_scope:
                for dir_name in affected_dirs:
                    suggestions["scopes"].append({
                        "scope": dir_name,
                        "confidence": 0.7,
                        "reason": f"Files in {dir_name}/ directory modified"
                    })
            
            # Generate subject suggestions
            if len(staged_files) == 1:
                file_name = staged_files[0].split("/")[-1]
                suggestions["subjects"].append({
                    "subject": f"update {file_name}",
                    "confidence": 0.6,
                    "reason": "Single file modification"
                })
            elif "docs" in detected_patterns:
                suggestions["subjects"].append({
                    "subject": "update documentation",
                    "confidence": 0.8,
                    "reason": "Documentation files modified"
                })
            elif "tests" in detected_patterns:
                suggestions["subjects"].append({
                    "subject": "add/update tests",
                    "confidence": 0.7,
                    "reason": "Test files modified"
                })
            
            suggestions["analysis"] = {
                "staged_files_count": len(staged_files),
                "detected_patterns": list(detected_patterns),
                "affected_directories": list(affected_dirs),
                "file_types": list(set(f.split(".")[-1] for f in staged_files if "." in f))
            }
        
        # Sort suggestions by confidence
        suggestions["types"].sort(key=lambda x: x["confidence"], reverse=True)
        suggestions["scopes"].sort(key=lambda x: x["confidence"], reverse=True)
        suggestions["subjects"].sort(key=lambda x: x["confidence"], reverse=True)
        
        return {
            "success": True,
            "repository_path": repo_path,
            "implementation": target_service.git_implementation,
            "enhanced_features_used": target_service.git_enabled,
            "suggestions": suggestions,
            "staged_files": status["staged_files"]
        }
    except Exception as e:
        logger.error(f"Failed to generate smart commit suggestions: {e}")
        return {
            "success": False,
            "error": str(e),
            "repository_path": repo_path
        }


@mcp.tool()
def batch_commit_analysis(
    repo_path: str,
    file_groups: List[Dict[str, Any]],
    generate_messages: bool = True
) -> Dict[str, Any]:
    """
    Analyze multiple file groups for batch commit operations.
    
    Helps organize staged changes into logical commit groups with
    appropriate commit messages for each group.
    
    Args:
        repo_path: Path to git repository
        file_groups: List of file groups with metadata
        generate_messages: Whether to generate commit messages for each group
        
    Returns:
        Dict containing batch commit analysis and suggestions
    """
    try:
        # Initialize service for the specified repository
        try:
            target_service = CommitzenService(repo_path=repo_path)
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to initialize service for repository '{repo_path}': {e}",
                "repository_path": repo_path
            }
        
        batch_analysis = []
        
        for i, group in enumerate(file_groups):
            group_files = group.get("files", [])
            group_description = group.get("description", f"Group {i+1}")
            
            if not group_files:
                continue
            
            # Analyze this group of files
            group_analysis = {
                "group_id": i,
                "description": group_description,
                "files": group_files,
                "file_count": len(group_files)
            }
            
            if generate_messages:
                # Generate smart suggestions for this group
                group_analysis["suggested_messages"] = [
                    {
                        "type": "feat",
                        "subject": f"implement {group_description}",
                        "confidence": 0.7
                    }
                ]
            
            batch_analysis.append(group_analysis)
        
        return {
            "success": True,
            "repository_path": repo_path,
            "implementation": target_service.git_implementation,
            "batch_analysis": batch_analysis,
            "total_groups": len(batch_analysis),
            "total_files": sum(group["file_count"] for group in batch_analysis)
        }
    except Exception as e:
        logger.error(f"Failed to analyze batch commits: {e}")
        return {
            "success": False,
            "error": str(e),
            "repository_path": repo_path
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
