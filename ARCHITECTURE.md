# 🏗️ SentinelAI Architecture

## System Overview

SentinelAI is a microservices-based application composed of three main services:

```
┌─────────────────────────────────────────────────────────┐
│                     User Browser                         │
│                   (http://localhost:3000)                │
└──────────────────────┬──────────────────────────────────┘
                       │
                       │ HTTP/REST
                       ▼
┌─────────────────────────────────────────────────────────┐
│              Frontend Service (React + Vite)            │
│  - User Interface                                       │
│  - Analysis configuration                               │
│  - Results visualization                                │
│  - Report download                                      │
└──────────────────────┬──────────────────────────────────┘
                       │
                       │ REST API
                       ▼
┌─────────────────────────────────────────────────────────┐
│             Backend Service (FastAPI)                   │
│  ┌─────────────────────────────────────────────────┐   │
│  │          API Endpoints                          │   │
│  │  - /analyze (POST) - Start analysis             │   │
│  │  - /analyze/{id} (GET) - Get status             │   │
│  │  - /reports/{id} (GET) - Download report        │   │
│  │  - /health (GET) - Health check                 │   │
│  └─────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────┐   │
│  │          Analyzer Modules                       │   │
│  │  ┌─────────────────┐  ┌─────────────────┐      │   │
│  │  │  Log Analyzer   │  │Security Analyzer│      │   │
│  │  │  - Regex match  │  │  - Pattern match│      │   │
│  │  │  - Attack detect│  │  - Vuln detect  │      │   │
│  │  └────────┬────────┘  └────────┬────────┘      │   │
│  │           │                     │               │   │
│  │           └──────────┬──────────┘               │   │
│  │                      │                          │   │
│  │                      ▼                          │   │
│  │           ┌──────────────────┐                 │   │
│  │           │  AI Integration  │                 │   │
│  │           │  (Ollama Client) │                 │   │
│  │           └──────────┬───────┘                 │   │
│  └──────────────────────┼─────────────────────────┘   │
└─────────────────────────┼─────────────────────────────┘
                          │
                          │ HTTP API
                          ▼
┌─────────────────────────────────────────────────────────┐
│              Ollama Service (AI Models)                 │
│  - Model: llama3.2, codellama, mistral, etc.           │
│  - Endpoint: /api/generate                             │
│  - Local inference (no external API calls)             │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                  Volume Mounts                          │
│  /analysis -> User's project directory (read-only)     │
│  /app/reports -> Analysis reports storage              │
│  ollama_data -> Ollama models persistent storage       │
└─────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Frontend (React + Vite)

**Technology Stack:**
- React 18
- Vite (build tool)
- Lucide React (icons)
- Native CSS (no framework)

**Responsibilities:**
- Collect analysis parameters from user
- Display analysis progress in real-time
- Visualize results with severity indicators
- Download full JSON reports

**Key Files:**
- `src/App.jsx` - Main application component
- `src/main.jsx` - Entry point
- `index.html` - HTML template

### 2. Backend (FastAPI)

**Technology Stack:**
- FastAPI (async Python web framework)
- Uvicorn (ASGI server)
- httpx (async HTTP client for Ollama)
- Pydantic (data validation)

**Responsibilities:**
- Receive and validate analysis requests
- Coordinate analyzer modules
- Manage background tasks
- Generate and serve reports
- Proxy requests to Ollama

**Key Files:**
- `main.py` - API endpoints and application logic
- `analyzers/log_analyzer.py` - Log analysis module
- `analyzers/security_analyzer.py` - Security analysis module

### 3. Ollama Service

**Technology Stack:**
- Ollama (LLM runtime)
- Supported models: llama3.2, codellama, mistral, etc.

**Responsibilities:**
- Run LLM inference locally
- Generate AI insights and recommendations
- No external API calls (fully local)

## Data Flow

### Analysis Request Flow

1. **User initiates analysis** (Frontend)
   ```
   User fills form → Clicks "Start Analysis"
   ```

2. **Frontend sends request** to Backend
   ```javascript
   POST /analyze
   {
     "project_path": "/path/to/project",
     "analysis_types": ["security", "logs"],
     "ollama_model": "llama3.2"
   }
   ```

3. **Backend creates task** and returns task_id
   ```json
   {
     "task_id": "abc-123-def",
     "status": "queued"
   }
   ```

4. **Background analysis begins**
   - Security Analyzer scans code files
   - Log Analyzer scans log files
   - Pattern matching for vulnerabilities
   - Ollama called for AI insights

5. **Frontend polls for status**
   ```javascript
   GET /analyze/{task_id}
   // Every 2 seconds until complete
   ```

6. **Results displayed** in real-time
   - Progress bar updates
   - Statistics shown
   - AI recommendations displayed

7. **User downloads report**
   ```javascript
   GET /reports/{task_id}
   // Returns JSON file
   ```

## Security Patterns

### Log Analyzer Patterns

```python
attack_patterns = {
    'sql_injection': [
        r"(\%27)|(\')|(\-\-)|(\%23)|(#)",
        r"(union.*select)|(select.*from)",
        ...
    ],
    'xss': [
        r"<script[^>]*>.*?</script>",
        r"javascript:",
        ...
    ],
    ...
}
```

### Security Analyzer Patterns

```python
security_patterns = {
    'hardcoded_secrets': [
        (r'password\s*=\s*["\'][^"\']+["\']', 'Hardcoded password'),
        (r'api[_-]?key\s*=\s*["\'][^"\']+["\']', 'Hardcoded API key'),
        ...
    ],
    'unsafe_functions': [
        (r'\beval\s*\(', 'Use of eval()'),
        ...
    ],
    ...
}
```

## AI Integration

### Ollama Prompt Structure

```python
prompt = f"""You are a security expert analyzing {context}.

Analysis Summary:
{statistics}

Top Issues:
{formatted_issues}

Please provide:
1. Assessment of severity
2. Top 3 recommended actions
3. Additional context

Keep response concise (max 200 words)."""
```

### Response Processing

```python
response = await client.post(
    f"{OLLAMA_HOST}/api/generate",
    json={
        "model": self.model,
        "prompt": prompt,
        "stream": False
    }
)
ai_insights = response.json().get("response", "")
```

## Scalability Considerations

### Current Limitations
- In-memory task storage (use Redis for production)
- Single-worker backend (scale with Kubernetes)
- File-based reports (use S3/MinIO for production)

### Future Enhancements
- **Redis**: For distributed task queue
- **PostgreSQL**: For persistent storage
- **Celery**: For distributed task processing
- **Kubernetes**: For horizontal scaling
- **MinIO**: For object storage

## Extension Points

### Adding New Analyzers

1. Create new analyzer class:
```python
class MyAnalyzer:
    async def analyze(self, project_path: str) -> Dict[str, Any]:
        # Your logic
        return results
```

2. Register in `main.py`:
```python
from analyzers.my_analyzer import MyAnalyzer

if "my_analysis" in analysis_types:
    analyzer = MyAnalyzer(OLLAMA_HOST, model)
    results["analyses"]["my_analysis"] = await analyzer.analyze(path)
```

3. Update frontend to include new analysis type

### Adding New AI Models

Simply pull the model in Ollama:
```bash
docker exec -it sentinelai-ollama ollama pull new-model
```

Then select it in the frontend dropdown.

## Performance Optimization

### Current Optimizations
- Read-only mount for project directory
- Limit log analysis to last 1000 lines
- Limit code analysis to first 50 files
- Async I/O throughout
- Background task processing

### Benchmarks (approximate)
- Small project (<50 files, <5 logs): ~30 seconds
- Medium project (50-200 files, 5-20 logs): ~2 minutes
- Large project (200+ files, 20+ logs): ~5 minutes

*Note: Time heavily depends on Ollama model and hardware*

## Monitoring & Debugging

### Health Check Endpoint
```bash
curl http://localhost:8000/health
```

### Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f ollama
```

### Container Status
```bash
docker-compose ps
```

## Network Architecture

All services communicate through a Docker bridge network:

```
sentinelai-network (bridge)
├── sentinelai-frontend (3000)
├── sentinelai-backend (8000)
└── sentinelai-ollama (11434)
```

External access:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Ollama: http://localhost:11434 (optional)
