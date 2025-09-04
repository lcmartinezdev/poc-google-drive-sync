# AI Coding Agent Instructions

## Project Overview
This is a proof-of-concept Python application for Google Drive synchronization. The project is in early development stage with minimal implementation.

## Development Environment

### Package Management
- **Tool**: `uv` (modern Python package manager)
- **Python Version**: 3.13 (specified in `.python-version`)
- **Key Commands**:
  - `uv sync` - Install dependencies and create virtual environment
  - `uv add <package>` - Add new dependencies
  - `uv run python main.py` - Run the main application
  - `uv run python -m pytest` - Run tests (when implemented)

### Project Structure
- `main.py` - Entry point with minimal hello world implementation
- `pyproject.toml` - Project configuration and dependencies
- `uv.lock` - Locked dependency versions for reproducible builds
- `.python-version` - Python version specification for pyenv/uv

## Current Dependencies
- `requests>=2.32.5` - HTTP library (likely for Google Drive API calls)

## Development Patterns

### When Adding Google Drive Integration
- Use `uv add google-api-python-client google-auth-httplib2 google-auth-oauthlib` for official Google APIs
- Consider adding `python-dotenv` for environment variable management
- Authentication credentials should be handled via environment variables, not committed to repo

### Code Organization Recommendations
- Create `src/` directory for main application code
- Add `tests/` directory for test files
- Consider modules like:
  - `src/auth.py` - Google OAuth authentication
  - `src/drive_client.py` - Google Drive API wrapper
  - `src/sync.py` - Synchronization logic
  - `src/config.py` - Configuration management

### Common Workflow
1. Use `uv add` to install new dependencies
2. Run code with `uv run python main.py`
3. Dependencies are automatically managed in `pyproject.toml` and `uv.lock`

## Key Considerations
- Project uses Python 3.13 features - ensure compatibility when adding dependencies
- The `.venv` directory is gitignored - virtual environment is managed by uv
- No testing framework configured yet - consider adding pytest when implementing tests
- README.md is currently empty and should be populated as features are developed

## Environment Setup for New Contributors
```bash
# Ensure uv is installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone and setup
git clone <repo>
cd poc-google-drive-sync
uv sync  # Creates .venv and installs dependencies
uv run python main.py  # Run the application
```
