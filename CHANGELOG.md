## v0.3.0 (2025-07-09)

### Feat

- **build**: add bump target to Makefile for version bumping Add 'make bump' command that runs 'cz bump' through commitizen. - Add bump target to .PHONY declaration - Add help text for bump command - Implement bump target using 'uv tool run --from commitizen cz bump' - Enables easy version bumping with conventional commits
- **mcp**: implement dynamic repository targeting for MCP tools
- **mcp**: add repository targeting support for MCP server - Add COMMITIZEN_REPO_PATH environment variable support to CommitzenService - Allow MCP server to target different git repositories than where it runs from - Add comprehensive test suite for repository targeting functionality - Fix issue where server defaulted to operating in source directory - Support priority order: explicit repo_path env var current directory - Add 24 new tests covering various repository targeting scenarios - All 86 tests now pass including new repository targeting features
- **setup**: implement global Cline setup with consolidated documentation - Enhance configure_cline.py for global, project-agnostic MCP server setup - Create global Cline rules at ~/Documents/Cline/Rules/commitizen-workflow.md - Consolidate CLINE_SETUP.md and GLOBAL_SETUP.md into unified SETUP.md - Add comprehensive dependency checking and verification functions - Enable one-time setup that works across ALL projects automatically - Include safety-first commit workflow guidelines in global rules
- **git**: implement Task 3 - Add MCP Tools for Git Operations Add 7 new git MCP tools with comprehensive safety mechanisms. Implemented tools: get_git_status, preview_git_commit, execute_git_commit, generate_and_commit, validate_commit_readiness, stage_files_and_commit, commit_workflow_step. Enhanced generate_commit_message with include_git_preview parameter. Safety: force flags, dry-run defaults, input sanitization, path validation. Fixed original_cwd bug. Added comprehensive test suite. Total: 14 MCP tools (7 original + 7 new git tools)
- implement core git service with security enhancements
- implement git service with API verification and safety mechanisms
- implement git service with API verification and safety mechanisms

### Fix

- correct hatch version configuration path

## v0.2.0 (2025-07-09)

### Feat

- add version file configuration for commitizen
- complete project configuration and comprehensive documentation
- add development environment configuration to Makefile
- implement plugin adapter system for improved validation
- implement FastMCP server with comprehensive tools and resources
- implement CommitzenService with direct API integration
- add pytest as development dependency
- update test command to use pytest with uv, verbose output, and exit on failure
- add MCP SDK commands to Makefile
- setup MCP SDK and Commitizen dependencies with dynamic versioning

### Fix

- update main.py entry point for proper MCP server execution
- update server initialization and main entry point

## v0.1.0 (2025-07-09)
