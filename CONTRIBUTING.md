# Contributing to AgentBridge-CLI

Thank you for your interest in contributing to AgentBridge-CLI! 🦞

## How to Contribute

### Reporting Bugs
1. Check if the issue already exists in [Issues](https://github.com/gitstq/AgentBridge-CLI/issues)
2. If not, create a new issue with:
   - Clear description of the bug
   - Steps to reproduce
   - Expected vs actual behavior
   - Python version and OS

### Suggesting Features
1. Open an issue with the `[Feature Request]` label
2. Describe the feature and its use case
3. Explain why it would benefit the project

### Submitting Pull Requests
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes with clear commit messages
4. Add tests for new functionality
5. Ensure all tests pass: `python -m pytest tests/`
6. Submit a PR with a clear description

### Commit Message Convention
We follow the Angular commit convention:
- `feat: add new feature`
- `fix: fix a bug`
- `docs: update documentation`
- `refactor: code refactoring`
- `test: add or update tests`
- `chore: maintenance tasks`

### Adding a New Channel
1. Create a new file in `agentbridge/channels/`
2. Extend the `BaseChannel` class
3. Implement `get_info()`, `fetch()`, and `health_check()`
4. Register the channel in `agentbridge/channels/__init__.py`
5. Add tests in `tests/`
6. Update the README documentation

### Code Style
- Follow PEP 8
- Use type hints
- Add docstrings to all public functions/classes
- Keep external dependencies minimal (prefer stdlib)

## Development Setup

```bash
git clone https://github.com/gitstq/AgentBridge-CLI.git
cd AgentBridge-CLI
pip install -e .
```

## Questions?
Feel free to open an issue for any questions!
