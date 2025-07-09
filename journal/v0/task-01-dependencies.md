# Task 01: Add Dependencies and Configure Project Metadata

## Objective
Update the `pyproject.toml` file to include all required dependencies and configure proper project metadata for the Commitizen MCP Connector.

## Current State
- Basic `pyproject.toml` exists with minimal configuration
- No dependencies are currently defined
- Project metadata is incomplete

## Task Details

### 1. Add Required Dependencies
Add the following dependencies to the `[project]` section:

```toml
dependencies = [
    "commitizen>=3.0.0",
    "questionary>=2.0.0",
]
```

### 2. Update Project Metadata
Enhance the project configuration with:
- Proper description
- Author information
- License
- Keywords
- Classifiers

### 3. Add Development Dependencies (Optional)
Consider adding development dependencies in a separate section:

```toml
[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "black>=23.0.0",
    "ruff>=0.1.0",
]
```

## Expected Deliverables

### Updated pyproject.toml should include:
1. ✅ Commitizen dependency (>=3.0.0)
2. ✅ Questionary dependency for interactive prompts
3. ✅ Enhanced project metadata (description, author, etc.)
4. ✅ Proper Python version requirement (>=3.13)
5. ✅ Optional development dependencies section

## Success Criteria
- [ ] `pyproject.toml` contains all required dependencies
- [ ] Project metadata is complete and accurate
- [ ] File follows proper TOML formatting
- [ ] Dependencies are compatible with Python 3.13+

## Next Task
After completion, proceed to Task 02: Create Plugin Structure

## Notes
- Use `uv` for dependency management as specified in the original plan
- Ensure all dependencies are compatible with the target Python version
- Keep dependency versions flexible but with minimum requirements for stability
