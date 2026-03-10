# SentinelAI API Examples

This document provides detailed examples of using the SentinelAI API.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, no authentication is required (v0.1.0).

## Endpoints

### 1. Health Check

Check if the API and Ollama service are running.

**Request:**
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-03-10T10:30:00.000Z",
  "services": {
    "api": "healthy",
    "ollama": "healthy"
  }
}
```

### 2. List Ollama Models

Get all available Ollama models.

**Request:**
```bash
curl http://localhost:8000/ollama/models
```

**Response:**
```json
{
  "models": [
    {
      "name": "llama3.2",
      "modified_at": "2024-03-01T12:00:00Z",
      "size": 4661224320
    },
    {
      "name": "codellama",
      "modified_at": "2024-03-05T15:30:00Z",
      "size": 3826793728
    }
  ]
}
```

### 3. Pull Ollama Model

Download a new Ollama model.

**Request:**
```bash
curl -X POST "http://localhost:8000/ollama/pull?model_name=mistral"
```

**Response:**
```json
{
  "status": "success",
  "model": "mistral"
}
```

### 4. Start Analysis

Initiate a new security and log analysis.

**Request:**
```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "project_path": "/analysis",
    "analysis_types": ["security", "logs"],
    "ollama_model": "llama3.2"
  }'
```

**Parameters:**
- `project_path` (string, required): Path to project inside container (usually `/analysis`)
- `analysis_types` (array, required): Types of analysis to run (`["security", "logs"]`)
- `ollama_model` (string, optional): Ollama model to use (default: `"llama3.2"`)

**Response:**
```json
{
  "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "queued"
}
```

### 5. Get Analysis Status

Check the progress of an analysis task.

**Request:**
```bash
curl http://localhost:8000/analyze/a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

**Response (In Progress):**
```json
{
  "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "running",
  "progress": 45,
  "result": null
}
```

**Response (Completed):**
```json
{
  "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "completed",
  "progress": 100,
  "result": {
    "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "timestamp": "2024-03-10T10:35:00.000Z",
    "project_path": "/analysis",
    "analyses": {
      "security": {
        "total_files_scanned": 42,
        "files_with_issues": 5,
        "vulnerabilities": [...],
        "statistics": {
          "total_vulnerabilities": 12,
          "by_category": {
            "hardcoded_secrets": 3,
            "unsafe_functions": 5,
            "insecure_crypto": 4
          },
          "by_severity": {
            "critical": 3,
            "high": 5,
            "medium": 4
          }
        },
        "ai_recommendations": "Priority fixes: 1. Remove hardcoded API keys..."
      },
      "logs": {
        "total_logs_found": 3,
        "logs_analyzed": [...],
        "security_issues": [...],
        "statistics": {
          "total_issues": 23,
          "by_type": {
            "sql_injection": 12,
            "xss": 6,
            "path_traversal": 5
          },
          "by_severity": {
            "critical": 12,
            "high": 11
          }
        },
        "ai_insights": "Detected active SQL injection attempts..."
      }
    }
  }
}
```

### 6. Download Report

Download the full analysis report as JSON.

**Request:**
```bash
curl http://localhost:8000/reports/a1b2c3d4-e5f6-7890-abcd-ef1234567890 \
  -o report.json
```

**Response:**
Downloads a JSON file with the complete analysis results.

## Complete Workflow Example

### Shell Script

```bash
#!/bin/bash

# 1. Start analysis
echo "Starting analysis..."
RESPONSE=$(curl -s -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "project_path": "/analysis",
    "analysis_types": ["security", "logs"],
    "ollama_model": "llama3.2"
  }')

TASK_ID=$(echo $RESPONSE | jq -r '.task_id')
echo "Task ID: $TASK_ID"

# 2. Poll for status
while true; do
  STATUS=$(curl -s http://localhost:8000/analyze/$TASK_ID)
  TASK_STATUS=$(echo $STATUS | jq -r '.status')
  PROGRESS=$(echo $STATUS | jq -r '.progress')
  
  echo "Status: $TASK_STATUS ($PROGRESS%)"
  
  if [ "$TASK_STATUS" = "completed" ] || [ "$TASK_STATUS" = "failed" ]; then
    break
  fi
  
  sleep 2
done

# 3. Download report
if [ "$TASK_STATUS" = "completed" ]; then
  echo "Downloading report..."
  curl -o "report_$TASK_ID.json" \
    http://localhost:8000/reports/$TASK_ID
  echo "Report saved to: report_$TASK_ID.json"
else
  echo "Analysis failed"
  exit 1
fi
```

### Python Script

```python
import requests
import time
import json

API_BASE = "http://localhost:8000"

# 1. Start analysis
print("Starting analysis...")
response = requests.post(f"{API_BASE}/analyze", json={
    "project_path": "/analysis",
    "analysis_types": ["security", "logs"],
    "ollama_model": "llama3.2"
})

task_id = response.json()["task_id"]
print(f"Task ID: {task_id}")

# 2. Poll for status
while True:
    status_response = requests.get(f"{API_BASE}/analyze/{task_id}")
    status_data = status_response.json()
    
    task_status = status_data["status"]
    progress = status_data["progress"]
    
    print(f"Status: {task_status} ({progress}%)")
    
    if task_status in ["completed", "failed"]:
        break
    
    time.sleep(2)

# 3. Download report
if task_status == "completed":
    print("Downloading report...")
    report_response = requests.get(f"{API_BASE}/reports/{task_id}")
    
    with open(f"report_{task_id}.json", "w") as f:
        json.dump(report_response.json(), f, indent=2)
    
    print(f"Report saved to: report_{task_id}.json")
else:
    print("Analysis failed")
    exit(1)
```

### JavaScript/Node.js Script

```javascript
const axios = require('axios');
const fs = require('fs');

const API_BASE = 'http://localhost:8000';

async function runAnalysis() {
  // 1. Start analysis
  console.log('Starting analysis...');
  const { data: startData } = await axios.post(`${API_BASE}/analyze`, {
    project_path: '/analysis',
    analysis_types: ['security', 'logs'],
    ollama_model: 'llama3.2'
  });
  
  const taskId = startData.task_id;
  console.log(`Task ID: ${taskId}`);
  
  // 2. Poll for status
  while (true) {
    const { data: statusData } = await axios.get(`${API_BASE}/analyze/${taskId}`);
    
    console.log(`Status: ${statusData.status} (${statusData.progress}%)`);
    
    if (statusData.status === 'completed' || statusData.status === 'failed') {
      if (statusData.status === 'completed') {
        // 3. Download report
        console.log('Downloading report...');
        const { data: reportData } = await axios.get(`${API_BASE}/reports/${taskId}`);
        
        fs.writeFileSync(`report_${taskId}.json`, JSON.stringify(reportData, null, 2));
        console.log(`Report saved to: report_${taskId}.json`);
      } else {
        console.log('Analysis failed');
        process.exit(1);
      }
      break;
    }
    
    await new Promise(resolve => setTimeout(resolve, 2000));
  }
}

runAnalysis().catch(console.error);
```

## Error Responses

### 404 Not Found
```json
{
  "detail": "Task not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Failed to start analysis: <error message>"
}
```

## Rate Limiting

Currently, no rate limiting is implemented (v0.1.0).

## WebSocket Support

Not yet implemented. Use polling for now.

## Webhooks

Not yet implemented. Planned for future releases.
