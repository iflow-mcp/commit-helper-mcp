# Task 06: Documentation and Polish

## Objective
Create comprehensive documentation in `README.md` with setup instructions, usage examples, and API documentation for the MCP Commitizen Connector.

## Current State
- All core functionality is implemented and tested (from Tasks 01-05)
- Project is configured and working
- Need comprehensive documentation for users and developers

## Task Details

### 1. Create Comprehensive README.md
Replace the empty `README.md` with complete documentation:

```markdown
# Commitizen MCP Connector

A Model Context Protocol (MCP) connector for Commitizen that provides structured commit message generation through JSON-RPC communication.

## Overview

This project provides:
- **Custom Commitizen Plugin** (`mcp_cz`): A specialized plugin for MCP-focused commit message formatting
- **MCP Connector Script** (`mcp_connector.py`): JSON-RPC interface for programmatic commit message generation
- **Structured Workflow**: Seamless integration between MCP systems and Git commit workflows

## Features

- 🔌 **MCP Integration**: JSON-RPC 2.0 compliant interface for external systems
- 📝 **Custom Commit Types**: Includes standard types plus MCP-specific commit type
- 🛠️ **Interactive & Automated**: Works both interactively and programmatically
- 🔍 **Comprehensive Logging**: Detailed logging for debugging and monitoring
- ⚡ **Fast & Lightweight**: Minimal dependencies and quick response times

## Installation

### Prerequisites
- Python 3.13+
- `uv` package manager
- Git repository

### Setup
```bash
# Clone the repository
git clone <repository-url>
cd commitizen_mcp_connector

# Install dependencies
uv pip install -e .

# Verify installation
cz --name mcp_cz example
```

## Usage

### 1. Interactive Commitizen Plugin

Use the custom plugin directly with Commitizen:

```bash
# Generate commit message interactively
cz commit --name mcp_cz

# See example commit message
cz --name mcp_cz example

# View commit message schema
cz --name mcp_cz schema
```

### 2. MCP Connector (JSON-RPC Interface)

The MCP connector provides a JSON-RPC interface for programmatic access:

#### Generate Commit Message
```bash
echo '{"jsonrpc": "2.0", "id": "1", "method": "generate_commit_message", "params": {}}' | python mcp_connector.py
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": "1",
  "result": {
    "commit_message": "feat: add new feature implementation",
    "status": "success"
  }
}
```

#### Get Plugin Information
```bash
echo '{"jsonrpc": "2.0", "id": "2", "method": "get_plugin_info", "params": {}}' | python mcp_connector.py
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": "2",
  "result": {
    "plugin_name": "mcp_cz",
    "version": "0.1.0",
    "description": "MCP-specific Commitizen plugin",
    "example": "feat: add JSON-RPC request handling for commit generation"
  }
}
```

## Commit Message Format

The plugin follows a structured format:

```
<type>: <subject>

<body>
```

### Available Types
- `feat`: A new feature
- `fix`: A bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks
- `mcp`: MCP-specific changes

### Examples
```
feat: add JSON-RPC request handling for commit generation

Implemented MCPConnector class with support for generate_commit_message
and get_plugin_info methods. Added proper error handling and logging.
```

## API Reference

### JSON-RPC Methods

#### `generate_commit_message`
Generates a commit message using the interactive Commitizen plugin.

**Parameters:** `{}` (empty object)
**Returns:** Object with `commit_message` and `status` fields

#### `get_plugin_info`
Returns information about the MCP Commitizen plugin.

**Parameters:** `{}` (empty object)
**Returns:** Object with plugin metadata

### Error Codes
- `-32700`: Parse error (invalid JSON)
- `-32601`: Method not found
- `-32603`: Internal error
- `-32000`: Custom application errors

## Development

### Project Structure
```
commitizen_mcp_connector/
├── cz_mcp_plugin/           # Custom Commitizen plugin package
│   ├── __init__.py          # Package initialization
│   └── mcp_cz.py           # Main plugin implementation
├── mcp_connector.py         # MCP JSON-RPC connector script
├── test_connector.py        # Test suite
├── test_requests/           # JSON test files
│   ├── generate_commit.json
│   ├── get_plugin_info.json
│   └── invalid_method.json
├── pyproject.toml          # Project configuration
├── README.md               # This file
└── journal/                # Development documentation
    └── v0/                 # Task breakdown
```

### Running Tests
```bash
# Run the test suite
python test_connector.py

# Manual testing with specific requests
cat test_requests/get_plugin_info.json | python mcp_connector.py
```

### Configuration

The project uses `pyproject.toml` for configuration:

```toml
[tool.commitizen]
name = "mcp_cz"
version_provider = "pep621"
```

## Troubleshooting

### Common Issues

**Plugin not found:**
```bash
# Ensure the package is installed in development mode
uv pip install -e .
```

**JSON-RPC errors:**
- Check that input is valid JSON
- Ensure method names are correct
- Review logs in `mcp_connector.log`

**Interactive mode issues:**
- Ensure terminal supports interactive input
- Check that questionary is installed

### Logging

The MCP connector logs to both stderr and `mcp_connector.log`:
- Request/response information
- Error details
- Performance metrics

## Contributing

1. Follow the task-based development approach in `journal/v0/`
2. Ensure all tests pass before submitting changes
3. Update documentation for new features
4. Use conventional commits (preferably with this plugin!)

## License

MIT License - see LICENSE file for details.

## Changelog

### v0.1.0
- Initial implementation
- Custom Commitizen plugin with MCP-specific features
- JSON-RPC connector interface
- Comprehensive test suite
- Full documentation
```

### 2. Create Additional Documentation Files

Create `CHANGELOG.md`:
```markdown
# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-01-09

### Added
- Custom Commitizen plugin (`mcp_cz`) with MCP-specific commit types
- JSON-RPC 2.0 compliant MCP connector script
- Interactive commit message generation
- Comprehensive test suite with automated testing
- Full project documentation and setup instructions
- Logging and error handling throughout the system

### Features
- Support for standard commit types plus MCP-specific type
- Programmatic commit message generation via JSON-RPC
- Plugin information retrieval
- Dry-run mode for safe testing
- Structured project configuration with pyproject.toml

### Technical
- Python 3.13+ compatibility
- UV package manager integration
- Entry point configuration for easy installation
- Comprehensive error handling and validation
```

### 3. Clean Up and Polish Code
Review all files for:
- Consistent formatting
- Complete docstrings
- Proper error handling
- Code comments where needed

### 4. Final Verification
Run through the complete workflow:
```bash
# Install and test
uv pip install -e .
cz --name mcp_cz example
python test_connector.py

# Test JSON-RPC interface
echo '{"jsonrpc": "2.0", "id": "1", "method": "get_plugin_info", "params": {}}' | python mcp_connector.py
```

## Expected Deliverables

### Files to Create/Update:
1. ✅ Complete `README.md` with comprehensive documentation
2. ✅ `CHANGELOG.md` with version history
3. ✅ Code review and cleanup
4. ✅ Final testing and verification
5. ✅ Usage examples and troubleshooting guide

## Success Criteria
- [ ] README.md provides complete setup and usage instructions
- [ ] All features are documented with examples
- [ ] API reference is complete and accurate
- [ ] Troubleshooting section addresses common issues
- [ ] Project structure is clearly explained
- [ ] Installation and testing procedures work as documented
- [ ] Code is clean, well-commented, and follows best practices

## Final Steps
After completion:
1. Commit all changes using the custom plugin
2. Tag the release as v0.1.0
3. Verify all documentation is accurate and complete

## Notes
- Focus on clarity and completeness in documentation
- Include practical examples that users can copy-paste
- Ensure all commands in documentation actually work
- The README should serve both end-users and developers
- Consider adding diagrams or flowcharts if helpful
