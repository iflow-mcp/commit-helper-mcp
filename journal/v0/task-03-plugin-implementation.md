# Task 03: Implement Custom Commitizen Plugin Logic

## Objective
Implement the core `McpCz` class in `cz_mcp_plugin/mcp_cz.py` with the custom Commitizen plugin functionality for MCP integration.

## Current State
- Plugin package structure exists (from Task 02)
- Dependencies are configured (from Task 01)
- `__init__.py` imports `McpCz` but the class doesn't exist yet

## Task Details

### 1. Create the Main Plugin File
Create `cz_mcp_plugin/mcp_cz.py` with the following implementation:

```python
"""
MCP-specific Commitizen plugin implementation.

This module provides the McpCz class that extends BaseCommitizen to provide
MCP-tailored commit message generation with structured prompts and formatting.
"""

from commitizen.plugin import BaseCommitizen
from typing import Dict, List, Any


class McpCz(BaseCommitizen):
    """
    Custom Commitizen plugin for MCP (Model Context Protocol) integration.
    
    This plugin provides a simplified commit message format optimized for
    MCP connector development and JSON-RPC communication workflows.
    """
    
    def questions(self) -> List[Dict[str, Any]]:
        """
        Define the interactive questions for commit message generation.
        
        Returns:
            List of question dictionaries for the commitizen prompt system.
        """
        return [
            {
                "type": "list",
                "name": "type",
                "message": "Select the type of change:",
                "choices": [
                    "feat: A new feature",
                    "fix: A bug fix",
                    "docs: Documentation changes",
                    "style: Code style changes (formatting, etc.)",
                    "refactor: Code refactoring",
                    "test: Adding or updating tests",
                    "chore: Maintenance tasks",
                    "mcp: MCP-specific changes",
                ],
            },
            {
                "type": "input",
                "name": "subject",
                "message": "Write a short description of the change:",
                "validate": lambda x: len(x.strip()) > 0 or "Subject cannot be empty",
            },
            {
                "type": "input",
                "name": "body",
                "message": "Provide additional context (optional):",
                "default": "",
            },
        ]
    
    def message(self, answers: Dict[str, str]) -> str:
        """
        Generate the final commit message from user answers.
        
        Args:
            answers: Dictionary containing user responses to questions.
            
        Returns:
            Formatted commit message string.
        """
        commit_type = answers["type"].split(":")[0]
        subject = answers["subject"].strip()
        body = answers.get("body", "").strip()
        
        # Build the commit message
        message = f"{commit_type}: {subject}"
        
        if body:
            message += f"\n\n{body}"
        
        return message
    
    def example(self) -> str:
        """
        Provide an example commit message.
        
        Returns:
            Example commit message string.
        """
        return "feat: add JSON-RPC request handling for commit generation"
    
    def schema(self) -> str:
        """
        Provide the commit message schema/pattern.
        
        Returns:
            Schema description string.
        """
        return (
            "<type>: <subject>\n"
            "\n"
            "<body>\n"
            "\n"
            "Types: feat, fix, docs, style, refactor, test, chore, mcp"
        )
```

### 2. Update Entry Point Configuration
Ensure the plugin is properly registered in `pyproject.toml` by adding:

```toml
[project.entry-points."commitizen.plugin"]
mcp_cz = "cz_mcp_plugin.mcp_cz:McpCz"
```

## Expected Deliverables

### Files to Create/Update:
1. ✅ `cz_mcp_plugin/mcp_cz.py` with complete McpCz implementation
2. ✅ Interactive questions for commit type, subject, and body
3. ✅ Message formatting logic
4. ✅ Example and schema methods
5. ✅ Proper type hints and documentation
6. ✅ Entry point configuration in pyproject.toml

## Success Criteria
- [ ] `McpCz` class properly extends `BaseCommitizen`
- [ ] All required methods are implemented (`questions`, `message`)
- [ ] Optional methods are provided (`example`, `schema`)
- [ ] Plugin includes MCP-specific commit type
- [ ] Input validation is implemented
- [ ] Code follows Python best practices with type hints
- [ ] Entry point is properly configured

## Next Task
After completion, proceed to Task 04: Create MCP Connector Script

## Notes
- The plugin should be simple but functional for the MCP use case
- Include proper error handling and validation
- The "mcp" commit type is specific to this project's needs
- Ensure the plugin works with the Commitizen CLI interface
- Test the plugin manually with `cz commit --name mcp_cz` after implementation
