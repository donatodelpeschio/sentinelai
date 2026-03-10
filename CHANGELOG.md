# Changelog

All notable changes to SentinelAI will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-03-10

### Added
- Initial release of SentinelAI
- Docker-based architecture with three services (Frontend, Backend, Ollama)
- Security analyzer for code vulnerabilities:
  - Hardcoded secrets detection
  - Unsafe function detection
  - Weak cryptography detection
  - File operation vulnerabilities
- Log analyzer for attack patterns:
  - SQL injection detection
  - XSS pattern detection
  - Path traversal detection
  - Command injection detection
- AI-powered insights using Ollama
- Web-based GUI with React
- REST API with FastAPI
- Real-time analysis progress tracking
- JSON report generation and download
- Support for multiple Ollama models (llama3.2, codellama, mistral)
- Comprehensive documentation (README, ARCHITECTURE)
- MIT License
- Example vulnerable code for testing
- Setup script for easy installation
- Makefile for common commands

### Supported Analysis Types
- Security analysis (code vulnerabilities)
- Log analysis (attack patterns)

### Supported File Types
**Code:** .py, .js, .ts, .php, .java, .rb, .go, .cs, .cpp, .c, .h, .swift, .kt  
**Logs:** .log, .txt (access logs, error logs)

### Known Limitations
- In-memory task storage (not persistent across restarts)
- No authentication/authorization
- Limited to first 50 code files and 1000 log lines
- No email notifications
- No scheduled scans

## [Unreleased]

### Planned Features
- [ ] PostgreSQL integration for persistent storage
- [ ] Redis for distributed task queue
- [ ] User authentication and multi-tenancy
- [ ] Email notifications on analysis completion
- [ ] Scheduled/recurring scans
- [ ] CI/CD integration (GitHub Actions, GitLab CI)
- [ ] More analyzers (dependency vulnerabilities, code quality metrics)
- [ ] Custom pattern configuration
- [ ] Historical trend analysis
- [ ] Team collaboration features
- [ ] Slack/Discord webhook integration
- [ ] CLI tool for command-line usage
- [ ] Pre-commit hook integration
