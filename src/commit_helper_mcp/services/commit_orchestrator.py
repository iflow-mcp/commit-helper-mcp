"""
Orchestrates complex workflows between Commitizen and Git operations.

This service coordinates between CommitzenCore and GitPythonCore to handle
complex workflows that require both services.
"""

import logging
from typing import Dict, Any, Optional, List

from .commitizen_core import CommitzenCore
from .gitpython_core import GitPythonCore, GitOperationError, NotAGitProjectError


logger = logging.getLogger(__name__)


class CommitOrchestrator:
    """Orchestrates complex workflows between Commitizen and Git operations."""
    
    def __init__(self, commitizen_core: CommitzenCore, gitpython_core: Optional[GitPythonCore]):
        """
        Initialize orchestrator with core services.
        
        Args:
            commitizen_core: CommitzenCore instance for message operations
            gitpython_core: Optional GitPythonCore instance for git operations
        """
        self.commitizen = commitizen_core
        self.git = gitpython_core
        self.git_enabled = gitpython_core is not None
        
        logger.info(f"Initialized CommitOrchestrator with git_enabled={self.git_enabled}")
    
    def preview_commit_operation(
        self, 
        message: str, 
        sign_off: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Orchestrate commit preview with message validation and git preview.
        
        Combines Commitizen message validation with git preview.
        
        Args:
            message: Commit message to preview
            sign_off: Whether to add sign-off to commit (default: True)
            **kwargs: Additional commit options
            
        Returns:
            Dict containing preview results and validation status
        """
        if not self.git_enabled:
            return {
                "error": "Git operations not available - not in a git repository",
                "git_enabled": False,
                "message": message
            }
        
        try:
            # Validate message using Commitizen
            is_valid = self.commitizen.validate_message(message)
            
            # Get git preview
            git_preview = self.git.preview_commit(message, sign_off=sign_off, **kwargs)
            
            return {
                "message": message,
                "is_valid": is_valid,
                "git_preview": git_preview,
                "git_enabled": True
            }
            
        except Exception as e:
            logger.error(f"Failed to preview commit operation: {e}")
            return {
                "error": str(e),
                "message": message,
                "git_enabled": True
            }
    
    def execute_commit_operation(
        self, 
        message: str, 
        force_execute: bool = False,
        sign_off: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Orchestrate commit execution with full validation pipeline.
        
        Combines message validation, safety checks, and execution.
        
        Args:
            message: Commit message
            force_execute: Must be True for actual execution
            sign_off: Whether to add sign-off to commit (default: True)
            **kwargs: Additional commit options
            
        Returns:
            Dict containing execution results
        """
        if not self.git_enabled:
            return {
                "error": "Git operations not available - not in a git repository",
                "success": False,
                "git_enabled": False
            }
        
        try:
            # Validate message format first
            is_valid = self.commitizen.validate_message(message)
            if not is_valid:
                return {
                    "error": "Invalid commit message format",
                    "success": False,
                    "message": message,
                    "is_valid": False,
                    "git_enabled": True
                }
            
            # Execute commit with safety checks
            result = self.git.execute_commit(
                message=message,
                force_execute=force_execute,
                sign_off=sign_off,
                **kwargs
            )
            
            # Add validation info to result
            result["is_valid"] = is_valid
            result["git_enabled"] = True
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to execute commit operation: {e}")
            return {
                "error": str(e),
                "success": False,
                "message": message,
                "git_enabled": True
            }
    
    def validate_commit_readiness(self, repo_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Comprehensive validation combining git status and message requirements.
        
        Args:
            repo_path: Optional repository path (uses current if not provided)
            
        Returns:
            Dict containing readiness status and recommendations
        """
        if not self.git_enabled:
            return {
                "ready_to_commit": False,
                "checks": {
                    "git_repository": False,
                    "has_staged_files": False,
                    "has_commitizen_config": True
                },
                "recommendations": ["Not in a git repository"],
                "git_enabled": False
            }
        
        try:
            # Get repository status
            status = self.git.get_repository_status()
            
            # Get Commitizen info
            commitizen_info = self.commitizen.get_info()
            
            # Perform checks
            checks = {
                "git_repository": status.get("is_git_repository", False),
                "has_staged_files": len(status.get("staged_files", [])) > 0,
                "has_commitizen_config": commitizen_info.get("config", {}).get("name") != "unknown",
                "has_unstaged_files": len(status.get("unstaged_files", [])) > 0,
                "has_untracked_files": len(status.get("untracked_files", [])) > 0
            }
            
            # Build recommendations
            recommendations = []
            if not checks["has_staged_files"]:
                recommendations.append("Stage files before committing (git add <files>)")
            if checks["has_unstaged_files"]:
                recommendations.append(f"You have {len(status['unstaged_files'])} unstaged files")
            if checks["has_untracked_files"]:
                recommendations.append(f"You have {len(status['untracked_files'])} untracked files")
            
            ready_to_commit = (
                checks["git_repository"] and 
                checks["has_staged_files"] and 
                checks["has_commitizen_config"]
            )
            
            return {
                "ready_to_commit": ready_to_commit,
                "checks": checks,
                "recommendations": recommendations,
                "repository_status": status,
                "commitizen_info": commitizen_info,
                "git_enabled": True
            }
            
        except Exception as e:
            logger.error(f"Failed to validate commit readiness: {e}")
            return {
                "ready_to_commit": False,
                "error": str(e),
                "checks": {},
                "recommendations": ["Error checking repository status"],
                "git_enabled": True
            }
    
    def smart_commit_suggestions(
        self, 
        repo_path: Optional[str] = None,
        analyze_changes: bool = True,
        suggest_type: bool = True,
        suggest_scope: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate intelligent commit suggestions based on repository changes.
        
        Args:
            repo_path: Optional repository path
            analyze_changes: Whether to analyze file changes
            suggest_type: Whether to suggest commit type
            suggest_scope: Whether to suggest scope
            
        Returns:
            Dict containing commit suggestions
        """
        if not self.git_enabled:
            return {
                "error": "Git operations not available",
                "suggestions": {},
                "git_enabled": False
            }
        
        try:
            suggestions = {}
            
            # Get repository status
            status = self.git.get_repository_status()
            staged_files = status.get("staged_files", [])
            
            if not staged_files:
                return {
                    "error": "No staged files to analyze",
                    "suggestions": {},
                    "git_enabled": True
                }
            
            # Analyze file patterns for type suggestion
            if suggest_type:
                file_patterns = {
                    "feat": ["src/", "lib/", "components/", "features/"],
                    "fix": ["fix", "bug", "issue"],
                    "docs": ["README", "docs/", ".md", "documentation"],
                    "test": ["test", "spec", "__tests__"],
                    "style": [".css", ".scss", ".less", "style"],
                    "refactor": ["refactor", "cleanup"],
                    "chore": ["package.json", "requirements", "Makefile", "config"],
                    "ci": [".github/", ".gitlab", "jenkins", "travis", "ci/"]
                }
                
                type_scores = {}
                for file_path in staged_files:
                    for commit_type, patterns in file_patterns.items():
                        if any(pattern in file_path for pattern in patterns):
                            type_scores[commit_type] = type_scores.get(commit_type, 0) + 1
                
                if type_scores:
                    suggested_type = max(type_scores, key=type_scores.get)
                    suggestions["type"] = {
                        "value": suggested_type,
                        "confidence": type_scores[suggested_type] / len(staged_files),
                        "reason": f"Based on {type_scores[suggested_type]} matching files"
                    }
            
            # Analyze directory structure for scope suggestion
            if suggest_scope:
                # Extract common directory prefixes
                directories = set()
                for file_path in staged_files:
                    parts = file_path.split('/')
                    if len(parts) > 1:
                        directories.add(parts[0])
                
                if len(directories) == 1:
                    suggestions["scope"] = {
                        "value": list(directories)[0],
                        "confidence": 1.0,
                        "reason": "All changes in single directory"
                    }
                elif len(directories) <= 3:
                    suggestions["scope"] = {
                        "value": "/".join(sorted(directories)),
                        "confidence": 0.7,
                        "reason": f"Changes across {len(directories)} directories"
                    }
            
            # Get available commit types from Commitizen
            commit_types = self.commitizen.get_commit_types()
            
            return {
                "suggestions": suggestions,
                "staged_files": staged_files,
                "available_types": commit_types,
                "git_enabled": True
            }
            
        except Exception as e:
            logger.error(f"Failed to generate commit suggestions: {e}")
            return {
                "error": str(e),
                "suggestions": {},
                "git_enabled": True
            }
    
    def batch_commit_analysis(
        self, 
        repo_path: Optional[str],
        file_groups: List[Dict[str, Any]],
        generate_messages: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Analyze multiple file groups for batch commit operations.
        
        Args:
            repo_path: Repository path
            file_groups: List of file groups with metadata
            generate_messages: Whether to generate commit messages
            
        Returns:
            Dict containing batch analysis and suggestions
        """
        if not self.git_enabled:
            return {
                "error": "Git operations not available",
                "groups": [],
                "git_enabled": False
            }
        
        try:
            analyzed_groups = []
            
            for group in file_groups:
                group_analysis = {
                    "group_id": group.get("id", "unnamed"),
                    "files": group.get("files", []),
                    "description": group.get("description", "")
                }
                
                # Generate commit message if requested
                if generate_messages and group.get("type") and group.get("subject"):
                    try:
                        message = self.commitizen.generate_message({
                            "type": group["type"],
                            "subject": group["subject"],
                            "scope": group.get("scope"),
                            "body": group.get("body"),
                            "breaking": group.get("breaking", False),
                            "footer": group.get("footer")
                        })
                        
                        group_analysis["generated_message"] = message
                        group_analysis["is_valid"] = self.commitizen.validate_message(message)
                    except Exception as e:
                        group_analysis["message_error"] = str(e)
                
                analyzed_groups.append(group_analysis)
            
            return {
                "groups": analyzed_groups,
                "total_groups": len(file_groups),
                "valid_messages": len([g for g in analyzed_groups if g.get("is_valid", False)]),
                "git_enabled": True
            }
            
        except Exception as e:
            logger.error(f"Failed to analyze batch commits: {e}")
            return {
                "error": str(e),
                "groups": [],
                "git_enabled": True
            }
