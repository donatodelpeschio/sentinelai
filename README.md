# 🛡️ SentinelAI

AI-powered code security and log analysis platform using Docker and Ollama.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Docker](https://img.shields.io/badge/docker-required-blue.svg)
![Python](https://img.shields.io/badge/python-3.11-blue.svg)
![React](https://img.shields.io/badge/react-18-blue.svg)
[![Buy Me a Coffee](https://img.shields.io/badge/buy_me_a_coffee-donate-blue.svg)](https://buymeacoffee.com/donatodelpo)

## 🎯 Features

- 🔒 **Security Analysis**: Detect hardcoded secrets, unsafe functions, insecure crypto, and file operation vulnerabilities
- 📋 **Log Analysis**: Analyze access and error logs for SQL injection, XSS, path traversal, and command injection attempts
- 🤖 **AI-Powered Insights**: Get intelligent recommendations using Ollama (local LLM)
- 🐳 **Fully Dockerized**: Easy setup with Docker Compose
- 🎨 **Modern Web UI**: Clean, responsive React interface
- 📊 **Detailed Reports**: JSON reports with severity scoring and actionable recommendations

## 📸 Screen-shot
![screenshot2.png](screenshot/screenshot2.png)
![screenshot1.png](screenshot/screenshot1.png)

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose installed
- At least 8GB RAM (for Ollama)
- GPU recommended (optional, for faster AI analysis)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/donatodelpeschio/sentinelai.git
   cd sentinelai
   ```

2. **Start the services**
   ```bash
   docker-compose up -d
   ```

   This will start:
   - Ollama (AI model server) on port 11434
   - Backend API (FastAPI) on port 8000
   - Frontend GUI (React) on port 3000

3. **Pull an Ollama model** (first time only)
   ```bash
   docker exec -it sentinelai-ollama ollama pull llama3.2
   ```

4. **Open the web interface**
   ```
   http://localhost:3000
   ```

## 📖 Usage

### Via Web Interface

1. Open `http://localhost:3000`
2. Enter the path to your project (this will be mounted in Docker)
3. Select analysis types (Security, Logs, or both)
4. Choose an AI model
5. Click "Start Analysis"
6. View results and download the detailed JSON report

### Via API

**Start an analysis:**
```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "project_path": "/path/to/project",
    "analysis_types": ["security", "logs"],
    "ollama_model": "llama3.2"
  }'
```

**Check status:**
```bash
curl http://localhost:8000/analyze/{task_id}
```

**Download report:**
```bash
curl http://localhost:8000/reports/{task_id} -o report.json
```

## 🗂️ Project Structure

```
sentinelai/
├── backend/              # FastAPI backend
│   ├── analyzers/        # Analysis modules
│   │   ├── log_analyzer.py
│   │   └── security_analyzer.py
│   ├── main.py          # API endpoints
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/            # React frontend
│   ├── src/
│   │   ├── App.jsx      # Main component
│   │   └── main.jsx
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml   # Service orchestration
├── LICENSE             # MIT License
└── README.md
```

## 🔍 What It Analyzes

### Security Analysis
- **Hardcoded Secrets**: API keys, passwords, tokens
- **Unsafe Functions**: eval(), exec(), dangerous SQL queries
- **Weak Cryptography**: MD5, SHA1 usage
- **File Operations**: File inclusion vulnerabilities

### Log Analysis
- **SQL Injection** attempts
- **XSS (Cross-Site Scripting)** patterns
- **Path Traversal** attempts
- **Command Injection** patterns

## 🤖 Supported AI Models

SentinelAI uses Ollama for local AI analysis. Recommended models:

- `llama3.2` (default) - Fast and accurate
- `codellama` - Specialized for code
- `mistral` - Good balance of speed/quality

Pull additional models:
```bash
docker exec -it sentinelai-ollama ollama pull codellama
```

## ⚙️ Configuration

### Mount Your Project

Edit `docker-compose.yml` to mount your project directory:

```yaml
services:
  backend:
    volumes:
      - /path/to/your/project:/analysis:ro
```

### GPU Support

If you have an NVIDIA GPU, the docker-compose.yml is already configured. Otherwise, remove the `deploy` section under the `ollama` service.

### Environment Variables

- `OLLAMA_HOST`: Ollama API endpoint (default: http://ollama:11434)
- `VITE_API_URL`: Backend API URL for frontend (default: http://localhost:8000)

## 📊 Example Output

```json
{
  "task_id": "abc-123",
  "timestamp": "2024-03-10T10:30:00Z",
  "analyses": {
    "security": {
      "total_files_scanned": 150,
      "total_vulnerabilities": 12,
      "by_severity": {
        "critical": 2,
        "high": 5,
        "medium": 5
      },
      "ai_recommendations": "Priority fixes: 1. Remove hardcoded API keys..."
    },
    "logs": {
      "total_logs_found": 3,
      "total_issues": 45,
      "by_type": {
        "sql_injection": 23,
        "xss": 12,
        "path_traversal": 10
      },
      "ai_insights": "Detected active SQL injection attempts..."
    }
  }
}
```

## 🛠️ Development

### Running Locally (without Docker)

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### Adding New Analyzers

Create a new analyzer in `backend/analyzers/`:

```python
class MyAnalyzer:
    async def analyze(self, project_path: str) -> Dict[str, Any]:
        # Your analysis logic
        return results
```

Register it in `backend/main.py`.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Ollama](https://ollama.ai/) for local LLM inference
- [FastAPI](https://fastapi.tiangolo.com/) for the backend framework
- [React](https://react.dev/) for the frontend

## 📧 Contact

Donato del Peschio - [@donatodelpeschio](https://donatodelpeschio.it)

[![Buy Me a Coffee](https://img.shields.io/badge/Buy_Me_a_Coffee-Support-yellow?logo=buymeacoffee)](https://buymeacoffee.com/donatodelpo)

Project Link: [https://github.com/donatodelpeschio/sentinelai](https://github.com/yourusername/sentinelai)

---

**⭐ If you find this project useful, please consider giving it a star!**
