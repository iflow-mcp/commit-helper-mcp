# Setting Up Commitizen MCP Connector with Cline

This guide will help you configure the Commitizen MCP Connector to work with Cline for automated commit message generation and git operations.

## Quick Setup

### Step 1: Test the Server
First, verify the server works correctly:

```bash
cd /Users/jcarroll/Projects/commitizen_mcp_connector
uv run python main.py
```

### Step 2: Configure Cline MCP Server

In VSCode with Cline:

1. **Open Cline Settings**: 
   - Press `Cmd/Ctrl + Shift + P`
   - Type "Cline: Open Settings"
   - Select it from the dropdown

2. **Add MCP Server Configuration**:
   In the MCP Servers section, add this configuration:

```json
{
  "name": "commitizen-mcp-connector",
  "command": "uv",
  "args": ["run", "python", "main.py"],
  "cwd": "/Users/jcarroll/Projects/commitizen_mcp_connector"
}
```

3. **Restart Cline**: 
   - Close and reopen the Cline panel
   - Or restart VSCode entirely

### Step 3: Verify Connection

Ask Cline to test the connection:
> "Use the health_check tool to verify the Commitizen MCP server is working"

You should see a response indicating the server is healthy and connected.

## Available Tools for Cline

Once configured, Cline will have access to these powerful tools:

### Core Commit Message Tools
- **`generate_commit_message`** - Generate conventional commit messages
- **`validate_commit_message`** - Check if messages follow your project's rules
- **`get_commit_types`** - See available commit types (feat, fix, docs, etc.)
- **`get_commit_questions`** - Get guided questions for commit creation

### Git Operations (with Safety Features)
- **`get_git_status`** - Check repository status and staged files
- **`preview_git_commit`** - Preview commits before executing (safe)
- **`execute_git_commit`** - Actually commit changes (requires force flag)
- **`validate_commit_readiness`** - Check if repository is ready for commit
- **`generate_and_commit`** - Complete workflow in one step

### Advanced Workflow Tools
- **`stage_files_and_commit`** - Stage specific files and commit
- **`commit_workflow_step`** - Multi-step commit workflow with approval

### Configuration & Health
- **`health_check`** - Verify server status
- **`refresh_configuration`** - Reload Commitizen config

## Usage Examples with Cline

### Example 1: Generate a Commit Message
> "Generate a commit message for adding user authentication feature with JWT tokens"

Cline will use `generate_commit_message` with appropriate parameters.

### Example 2: Complete Git Workflow
> "Check what files are staged, generate an appropriate commit message, and show me a preview of the commit"

Cline can:
1. Use `get_git_status` to see staged files
2. Use `generate_commit_message` based on the changes
3. Use `preview_git_commit` to show what will happen

### Example 3: Safe Commit Execution
> "Generate a commit message for the bug fix and commit the changes"

Cline will:
1. Generate the message
2. Show a preview
3. Ask for your confirmation before executing with `force_execute=True`

## Project Configuration

For each project you want to use this with, ensure you have Commitizen configuration in `pyproject.toml`:

```toml
[tool.commitizen]
name = "cz_conventional_commits"
tag_format = "v$version"
version_scheme = "semver"
version_provider = "pep621"
update_changelog_on_bump = true
```

## Safety Features

The server includes multiple safety mechanisms:

- **Preview First**: All git operations default to preview mode
- **Explicit Confirmation**: Actual commits require `force_execute=True`
- **Repository Validation**: Prevents operations in invalid git repos
- **Message Validation**: Ensures commit messages follow your project's rules
- **Dry-run Defaults**: Most operations show what would happen without executing

## Troubleshooting

### Server Won't Connect
1. Check that the server starts without errors: `uv run python main.py`
2. Verify the path in Cline's MCP configuration is correct
3. Restart Cline after configuration changes

### Invalid Commit Messages
1. Use `health_check` to verify configuration
2. Check your project's Commitizen configuration
3. Use `get_commit_types` to see available types

### Git Operations Fail
1. Ensure you're in a git repository
2. Use `validate_commit_readiness` to check repository status
3. Stage files before committing: `git add .`

## Advanced Usage

### Multi-step Workflow
Use `commit_workflow_step` for complex workflows:

1. **Generate**: Create commit message from parameters
2. **Preview**: Show git preview with staged files
3. **Approve**: Validate readiness and get user approval
4. **Execute**: Perform actual commit

### Selective File Commits
Use `stage_files_and_commit` to commit only specific files:
- Specify exact file paths
- Preview before execution
- Commit only what you want

## Benefits with Cline

1. **Consistent Commits**: Always follow conventional commit format
2. **Safety First**: Preview operations before execution
3. **Project Aware**: Automatically detects your Commitizen configuration
4. **Workflow Integration**: Seamlessly integrates with your development process
5. **Error Prevention**: Validates messages and repository state

## Next Steps

1. Test the basic setup with `health_check`
2. Try generating a commit message for your current changes
3. Use the preview tools to see git operations before executing
4. Gradually adopt the workflow tools for more complex scenarios

The server is designed to be safe by default - it will always show you what it's going to do before doing it, and requires explicit confirmation for destructive operations.
