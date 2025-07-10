"""
Commitizen Service

Service class that wraps Commitizen's internal APIs for direct integration.
"""

import logging
from typing import Dict, List, Any, Optional

from commitizen import factory
from commitizen.config import BaseConfig
from commitizen.exceptions import CommitizenException, NotAGitProjectError

from .plugin_adapters import PluginAdapterFactory, PluginAdapter
from .gitpython_service import GitPythonService, GITPYTHON_AVAILABLE, NotAGitProjectError as GitPythonNotAGitProjectError


logger = logging.getLogger(__name__)


class CommitzenService:
    """Service class for direct Commitizen API integration."""
    
    def __init__(self, repo_path: Optional[str] = None):
        """
        Initialize the service with BaseConfig and committer factory.
        
        Args:
            repo_path: Optional path to git repository. If not provided, will check
                      COMMITIZEN_REPO_PATH environment variable, then fall back to
                      current working directory.
        """
        try:
            self.config = BaseConfig()
            self.committer = factory.committer_factory(self.config)
            
            # Initialize plugin adapter
            plugin_name = self.committer.__class__.__name__
            self.adapter = PluginAdapterFactory.create_adapter(plugin_name)
            
            # Determine repository path with priority:
            # 1. Explicit repo_path parameter
            # 2. COMMITIZEN_REPO_PATH environment variable
            # 3. Current working directory (default behavior)
            target_repo_path = repo_path
            if not target_repo_path:
                import os
                target_repo_path = os.environ.get("COMMITIZEN_REPO_PATH")
            
            # Initialize GitPython service with error handling
            try:
                if not GITPYTHON_AVAILABLE:
                    raise ImportError("GitPython is not available")
                
                self.git_service = GitPythonService(repo_path=target_repo_path)
                self.git_enabled = True
                self.git_implementation = "GitPython"
                logger.info(f"GitPython service initialized successfully for: {self.git_service.repo_path}")
            except (GitPythonNotAGitProjectError, NotAGitProjectError):
                self.git_service = None
                self.git_enabled = False
                self.git_implementation = None
                logger.info("Git service disabled - not in a git repository")
            except ImportError as e:
                self.git_service = None
                self.git_enabled = False
                self.git_implementation = None
                logger.warning(f"GitPython not available: {e}")
            except Exception as e:
                self.git_service = None
                self.git_enabled = False
                self.git_implementation = None
                logger.warning(f"Git service initialization failed: {e}")
            
            logger.info(f"Initialized CommitzenService with plugin: {plugin_name}")
            logger.info(f"Using adapter: {self.adapter.__class__.__name__}")
            logger.info(f"Git operations enabled: {self.git_enabled}")
            if target_repo_path:
                logger.info(f"Target repository: {target_repo_path}")
        except Exception as e:
            logger.error(f"Failed to initialize CommitzenService: {e}")
            raise RuntimeError(f"Service initialization failed: {e}")
    
    def refresh_config(self) -> None:
        """Reload configuration if it changes."""
        try:
            self.config = BaseConfig()
            self.committer = factory.committer_factory(self.config)
            
            # Refresh plugin adapter
            plugin_name = self.committer.__class__.__name__
            self.adapter = PluginAdapterFactory.create_adapter(plugin_name)
            
            logger.info("Configuration refreshed successfully")
            logger.info(f"Using adapter: {self.adapter.__class__.__name__}")
        except Exception as e:
            logger.error(f"Failed to refresh configuration: {e}")
            raise RuntimeError(f"Configuration refresh failed: {e}")
    
    def get_questions(self) -> List[Dict[str, Any]]:
        """Get interactive questions from current plugin."""
        try:
            if hasattr(self.committer, 'questions'):
                questions = self.committer.questions
                # Handle case where questions might be callable
                if callable(questions):
                    questions = questions()
                logger.debug(f"Retrieved {len(questions)} questions from plugin")
                return questions
            else:
                logger.warning("Current plugin does not support questions")
                return []
        except Exception as e:
            logger.error(f"Failed to get questions: {e}")
            raise RuntimeError(f"Failed to retrieve questions: {e}")
    
    def generate_message(self, answers: Dict[str, Any]) -> str:
        """Generate commit message from answers dictionary."""
        try:
            if hasattr(self.committer, 'message'):
                # Use adapter to map fields to plugin-specific format
                mapped_answers = self.adapter.map_fields(answers)
                logger.debug(f"Mapped answers: {mapped_answers}")
                
                message = self.committer.message(mapped_answers)
                logger.debug(f"Generated message: {message}")
                return message
            else:
                logger.error("Current plugin does not support message generation")
                raise RuntimeError("Plugin does not support message generation")
        except Exception as e:
            logger.error(f"Failed to generate message: {e}")
            raise RuntimeError(f"Message generation failed: {e}")
    
    def validate_message(self, message: str) -> bool:
        """Validate commit message format."""
        try:
            # First try plugin validation if available
            if hasattr(self.committer, 'pattern'):
                import re
                pattern = self.committer.pattern
                is_valid = bool(re.match(pattern, message))
                logger.debug(f"Plugin validation result: {is_valid}")
                return is_valid
            else:
                # Fall back to adapter validation
                is_valid = self.adapter.validate_message(message)
                logger.debug(f"Adapter validation result: {is_valid}")
                return is_valid
        except Exception as e:
            logger.error(f"Failed to validate message: {e}")
            raise RuntimeError(f"Message validation failed: {e}")
    
    def get_example(self) -> str:
        """Get example commit message."""
        try:
            if hasattr(self.committer, 'example'):
                example = self.committer.example
                # Handle case where example might be callable
                if callable(example):
                    example = example()
                # Ensure it's a string
                example_str = str(example) if example is not None else "No example available"
                logger.debug(f"Retrieved example: {example_str}")
                return example_str
            else:
                logger.warning("Current plugin does not provide example")
                return "No example available for current plugin"
        except Exception as e:
            logger.error(f"Failed to get example: {e}")
            raise RuntimeError(f"Failed to retrieve example: {e}")
    
    def get_schema(self) -> Dict[str, Any]:
        """Get commit message schema."""
        try:
            if hasattr(self.committer, 'schema'):
                schema = self.committer.schema
                # Handle case where schema might be callable
                if callable(schema):
                    schema = schema()
                # Ensure it's a dict
                if isinstance(schema, dict):
                    logger.debug("Retrieved schema from plugin")
                    return schema
                else:
                    logger.debug("Schema is not a dict, wrapping it")
                    return {"schema": schema}
            elif hasattr(self.committer, 'schema_pattern'):
                # Some plugins might use schema_pattern instead
                schema_pattern = self.committer.schema_pattern
                logger.debug("Retrieved schema pattern from plugin")
                return {"pattern": schema_pattern}
            else:
                logger.warning("Current plugin does not provide schema")
                return {"message": "No schema available for current plugin"}
        except Exception as e:
            logger.error(f"Failed to get schema: {e}")
            raise RuntimeError(f"Failed to retrieve schema: {e}")
    
    def get_info(self) -> Dict[str, Any]:
        """Get comprehensive plugin information."""
        try:
            info = {
                "plugin_name": self.committer.__class__.__name__,
                "plugin_module": self.committer.__class__.__module__,
                "config": {
                    "name": getattr(self.config, 'name', 'unknown'),
                    "version": getattr(self.config, 'version', 'unknown'),
                    "tag_format": getattr(self.config, 'tag_format', None),
                },
                "capabilities": {
                    "has_questions": hasattr(self.committer, 'questions'),
                    "has_message": hasattr(self.committer, 'message'),
                    "has_pattern": hasattr(self.committer, 'pattern'),
                    "has_example": hasattr(self.committer, 'example'),
                    "has_schema": hasattr(self.committer, 'schema') or hasattr(self.committer, 'schema_pattern'),
                }
            }
            
            # Add example if available
            if info["capabilities"]["has_example"]:
                info["example"] = self.get_example()
            
            # Add pattern if available
            if info["capabilities"]["has_pattern"]:
                info["pattern"] = getattr(self.committer, 'pattern', None)
            
            logger.debug("Retrieved comprehensive plugin info")
            return info
        except Exception as e:
            logger.error(f"Failed to get info: {e}")
            raise RuntimeError(f"Failed to retrieve plugin info: {e}")
    
    def get_commit_types(self) -> List[Dict[str, str]]:
        """Extract available commit types from questions."""
        try:
            questions = self.get_questions()
            commit_types = []
            
            for question in questions:
                if question.get('name') == 'prefix' and 'choices' in question:
                    # Handle different choice formats
                    choices = question['choices']
                    for choice in choices:
                        if isinstance(choice, dict):
                            # Choice is a dict with 'name' and 'value'
                            commit_types.append({
                                "name": choice.get('name', choice.get('value', str(choice))),
                                "value": choice.get('value', choice.get('name', str(choice)))
                            })
                        elif isinstance(choice, str):
                            # Choice is a simple string
                            commit_types.append({
                                "name": choice,
                                "value": choice
                            })
                        else:
                            # Fallback for other formats
                            commit_types.append({
                                "name": str(choice),
                                "value": str(choice)
                            })
                    break
            
            logger.debug(f"Extracted {len(commit_types)} commit types")
            return commit_types
        except Exception as e:
            logger.error(f"Failed to get commit types: {e}")
            raise RuntimeError(f"Failed to extract commit types: {e}")
    
    def preview_commit_operation(
        self, 
        message: str, 
        sign_off: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Preview git commit operation with message validation.
        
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
            # Validate message using existing Commitizen validation
            is_valid = self.validate_message(message)
            
            # Get git preview
            git_preview = self.git_service.preview_commit(message, sign_off=sign_off, **kwargs)
            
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
        Execute git commit with full validation pipeline.
        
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
            is_valid = self.validate_message(message)
            if not is_valid:
                return {
                    "error": "Invalid commit message format",
                    "success": False,
                    "message": message,
                    "is_valid": False,
                    "git_enabled": True
                }
            
            # Execute commit with safety checks
            result = self.git_service.execute_commit(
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
    
    def get_git_implementation_info(self) -> Dict[str, Any]:
        """Get information about the current git implementation."""
        return {
            "git_enabled": self.git_enabled,
            "implementation": self.git_implementation,
            "enhanced_features": self.git_enabled,  # GitPython always has enhanced features
            "features": {
                "basic_operations": self.git_enabled,
                "enhanced_status": self.git_enabled,
                "detailed_diffs": self.git_enabled,
                "commit_statistics": self.git_enabled,
                "repository_analytics": self.git_enabled
            }
        }
    
    def get_repository_status(self) -> Dict[str, Any]:
        """
        Get git repository status if available.
        
        Returns:
            Dict containing repository status or error info
        """
        # Get repository path for error responses
        repo_path = None
        if self.git_service:
            repo_path = str(self.git_service.repo_path)
        
        if not self.git_enabled:
            return {
                "error": "Git operations not available - not in a git repository",
                "git_enabled": False,
                "repository_path": repo_path
            }
        
        try:
            status = self.git_service.get_repository_status()
            status["git_enabled"] = True
            status["implementation"] = self.git_implementation
            return status
        except Exception as e:
            logger.error(f"Failed to get repository status: {e}")
            return {
                "error": str(e),
                "git_enabled": True,
                "implementation": self.git_implementation,
                "repository_path": repo_path,
                "staged_files": [],
                "staged_files_count": 0,
                "staging_clean": True,
                "is_git_repository": True
            }
