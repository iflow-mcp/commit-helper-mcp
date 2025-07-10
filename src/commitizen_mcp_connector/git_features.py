"""
Git Feature Detection

Detects available git implementations and their capabilities.
"""

import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

def detect_gitpython_availability() -> Dict[str, Any]:
    """
    Detect GitPython availability and capabilities.
    
    Returns:
        Dict with GitPython availability and feature information
    """
    gitpython_info = {
        "available": False,
        "version": None,
        "features": {
            "basic_operations": False,
            "enhanced_status": False,
            "detailed_diffs": False,
            "commit_statistics": False,
            "branch_management": False,
            "repository_analytics": False
        }
    }
    
    # Test GitPython availability
    try:
        import git
        from git import Repo, InvalidGitRepositoryError
        gitpython_info["available"] = True
        gitpython_info["version"] = git.__version__
        gitpython_info["features"] = {
            "basic_operations": True,
            "enhanced_status": True,
            "detailed_diffs": True,
            "commit_statistics": True,
            "branch_management": True,
            "repository_analytics": True
        }
        logger.info(f"GitPython available (version {git.__version__})")
    except ImportError as e:
        logger.debug(f"GitPython not available: {e}")
    
    return gitpython_info

def is_gitpython_available() -> bool:
    """
    Check if GitPython is available.
    
    Returns:
        True if GitPython is available, False otherwise
    """
    return detect_gitpython_availability()["available"]

def get_gitpython_version() -> str:
    """
    Get GitPython version.
    
    Returns:
        GitPython version string or "unavailable"
    """
    info = detect_gitpython_availability()
    return info["version"] if info["available"] else "unavailable"

def get_gitpython_features() -> Dict[str, bool]:
    """
    Get GitPython feature availability.
    
    Returns:
        Dict mapping feature names to availability
    """
    info = detect_gitpython_availability()
    return info["features"] if info["available"] else {}

def get_implementation_summary() -> Dict[str, Any]:
    """
    Get a summary of GitPython implementation status.
    
    Returns:
        Dict with summary information
    """
    gitpython_info = detect_gitpython_availability()
    
    return {
        "implementation": "GitPython",
        "available": gitpython_info["available"],
        "version": gitpython_info["version"],
        "features": gitpython_info["features"],
        "feature_count": sum(1 for available in gitpython_info["features"].values() if available)
    }
