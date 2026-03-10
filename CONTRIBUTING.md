# Contributing to SentinelAI

First off, thank you for considering contributing to SentinelAI! 🎉

## Code of Conduct

This project follows a simple code of conduct: Be respectful, be kind, and help make this project better for everyone.

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check existing issues to avoid duplicates.

**When submitting a bug report, include:**
- A clear and descriptive title
- Steps to reproduce the issue
- Expected behavior vs actual behavior
- Your environment (OS, Docker version, etc.)
- Screenshots if applicable
- Relevant logs from `docker-compose logs`

### Suggesting Enhancements

Enhancement suggestions are welcome! Please provide:
- A clear description of the enhancement
- Why this enhancement would be useful
- Possible implementation approach (if you have one)

### Pull Requests

1. **Fork the repository**
2. **Create a feature branch** (`git checkout -b feature/AmazingFeature`)
3. **Make your changes**
4. **Test thoroughly**
5. **Commit with clear messages** (`git commit -m 'Add some AmazingFeature'`)
6. **Push to your branch** (`git push origin feature/AmazingFeature`)
7. **Open a Pull Request**

## Development Setup

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- Node.js 20+ (for frontend development)

### Local Development

1. **Clone your fork:**
   ```bash
   git clone https://github.com/donatodelpeschio/sentinelai.git
   cd sentinelai
   ```

2. **Start with Docker:**
   ```bash
   ./setup.sh
   ```

3. **For backend development:**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```

4. **For frontend development:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## Project Structure

```
sentinelai/
├── backend/              # FastAPI backend
│   ├── analyzers/        # Analysis modules (add new analyzers here)
│   ├── main.py          # API endpoints
│   └── requirements.txt
├── frontend/            # React frontend
│   └── src/
│       └── App.jsx      # Main component
├── docker-compose.yml   # Service orchestration
└── docs/               # Documentation
```

## Coding Standards

### Python (Backend)

- Follow PEP 8
- Use type hints where possible
- Write docstrings for functions and classes
- Keep functions focused and small
- Use async/await for I/O operations

**Example:**
```python
async def analyze_file(file_path: Path) -> Dict[str, Any]:
    """
    Analyze a single file for security issues.
    
    Args:
        file_path: Path to the file to analyze
        
    Returns:
        Dictionary containing analysis results
    """
    # Implementation
    pass
```

### JavaScript/React (Frontend)

- Use functional components with hooks
- Keep components small and focused
- Use meaningful variable names
- Add comments for complex logic

**Example:**
```javascript
/**
 * Component for displaying analysis progress
 */
function AnalysisProgress({ progress, status }) {
  return (
    <div className="progress-bar">
      {/* Implementation */}
    </div>
  );
}
```

## Adding New Analyzers

Want to add a new type of analysis? Great!

1. **Create analyzer class** in `backend/analyzers/`:

```python
class MyAnalyzer:
    """Description of what this analyzer does"""
    
    def __init__(self, ollama_host: str, model: str):
        self.ollama_host = ollama_host
        self.model = model
    
    async def analyze(self, project_path: str) -> Dict[str, Any]:
        """
        Perform analysis on the project.
        
        Returns dict with structure:
        {
            "summary": "...",
            "issues": [...],
            "statistics": {...},
            "ai_insights": "..."
        }
        """
        # Your implementation
        return results
```

2. **Register in main.py:**

```python
from analyzers.my_analyzer import MyAnalyzer

if "my_analysis" in analysis_types:
    analyzer = MyAnalyzer(OLLAMA_HOST, model)
    results["analyses"]["my_analysis"] = await analyzer.analyze(path)
```

3. **Update frontend** to show results
4. **Add tests** for your analyzer
5. **Update documentation**

## Testing

### Backend Tests

```bash
cd backend
pytest tests/ -v
```

### Frontend Tests

```bash
cd frontend
npm test
```

### Integration Tests

```bash
docker-compose up -d
# Run integration tests
docker-compose down
```

## Documentation

- Update README.md for user-facing changes
- Update ARCHITECTURE.md for technical changes
- Add API examples to docs/API_EXAMPLES.md
- Update CHANGELOG.md

## Commit Messages

Use clear, descriptive commit messages:

- ✅ `Add SQL injection pattern detection`
- ✅ `Fix: Resolve memory leak in log analyzer`
- ✅ `Docs: Update API examples`
- ❌ `Fixed stuff`
- ❌ `Update`

**Format:**
```
<type>: <subject>

<body (optional)>

<footer (optional)>
```

**Types:** feat, fix, docs, style, refactor, test, chore

## Release Process

1. Update version in relevant files
2. Update CHANGELOG.md
3. Create release branch
4. Tag release: `git tag -a v0.2.0 -m "Release v0.2.0"`
5. Push tags: `git push origin v0.2.0`

## Questions?

Feel free to:
- Open an issue for discussion
- Ask in pull request comments
- Reach out to maintainers

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for making SentinelAI better! 🛡️
