"""
Log Analyzer Module
Analyzes access logs and error logs for security issues and anomalies
"""

import os
import re
import httpx
from pathlib import Path
from typing import Dict, List, Any
from collections import Counter
from datetime import datetime


class LogAnalyzer:
    """Analyzer for web server logs (Apache, Nginx, etc.)"""
    
    def __init__(self, ollama_host: str, model: str = "llama3.2"):
        self.ollama_host = ollama_host
        self.model = model
        
        # Common attack patterns
        self.attack_patterns = {
            'sql_injection': [
                r"(\%27)|(\')|(\-\-)|(\%23)|(#)",
                r"(union.*select)|(select.*from)|(insert.*into)",
                r"(drop.*table)|(exec.*xp_)",
            ],
            'xss': [
                r"<script[^>]*>.*?</script>",
                r"javascript:",
                r"onerror\s*=",
                r"onload\s*=",
            ],
            'path_traversal': [
                r"\.\./",
                r"\.\.\\",
                r"%2e%2e",
            ],
            'command_injection': [
                r";\s*(cat|ls|whoami|wget|curl)",
                r"\|\s*(cat|ls|whoami)",
            ]
        }
    
    async def analyze(self, project_path: str) -> Dict[str, Any]:
        """Analyze logs in the project directory"""
        results = {
            "total_logs_found": 0,
            "logs_analyzed": [],
            "security_issues": [],
            "statistics": {},
            "ai_insights": ""
        }
        
        # Find log files
        log_files = self._find_log_files(project_path)
        results["total_logs_found"] = len(log_files)
        
        if not log_files:
            results["ai_insights"] = "No log files found in the project directory."
            return results
        
        # Analyze each log file
        for log_file in log_files[:5]:  # Limit to first 5 log files
            log_analysis = await self._analyze_log_file(log_file)
            results["logs_analyzed"].append(log_analysis)
            results["security_issues"].extend(log_analysis["issues"])
        
        # Generate statistics
        results["statistics"] = self._generate_statistics(results["logs_analyzed"])
        
        # Get AI insights
        if results["security_issues"]:
            results["ai_insights"] = await self._get_ai_insights(results)
        
        return results
    
    def _find_log_files(self, project_path: str) -> List[Path]:
        """Find log files in the project"""
        log_files = []
        log_extensions = ['.log', '.txt']
        log_names = ['access', 'error', 'nginx', 'apache', 'application']
        
        for root, dirs, files in os.walk(project_path):
            # Skip hidden directories and common ignore patterns
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['node_modules', 'vendor', '.git']]
            
            for file in files:
                file_path = Path(root) / file
                # Check if file matches log patterns
                if (any(ext in file.lower() for ext in log_extensions) or
                    any(name in file.lower() for name in log_names)):
                    log_files.append(file_path)
        
        return log_files
    
    async def _analyze_log_file(self, log_file: Path) -> Dict[str, Any]:
        """Analyze a single log file"""
        analysis = {
            "file": str(log_file),
            "size_bytes": log_file.stat().st_size,
            "lines_analyzed": 0,
            "issues": []
        }
        
        try:
            # Read log file (limit to last 1000 lines for performance)
            with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                # Take last 1000 lines
                lines = lines[-1000:] if len(lines) > 1000 else lines
                analysis["lines_analyzed"] = len(lines)
                
                # Analyze each line
                for line_num, line in enumerate(lines, 1):
                    issues = self._check_line_for_attacks(line, line_num)
                    analysis["issues"].extend(issues)
        
        except Exception as e:
            analysis["error"] = str(e)
        
        return analysis
    
    def _check_line_for_attacks(self, line: str, line_num: int) -> List[Dict[str, Any]]:
        """Check a log line for attack patterns"""
        issues = []
        
        for attack_type, patterns in self.attack_patterns.items():
            for pattern in patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    issues.append({
                        "type": attack_type,
                        "severity": self._get_severity(attack_type),
                        "line_number": line_num,
                        "pattern": pattern,
                        "excerpt": line[:200]  # First 200 chars
                    })
                    break  # One issue per line per attack type
        
        return issues
    
    def _get_severity(self, attack_type: str) -> str:
        """Determine severity of attack type"""
        severity_map = {
            'sql_injection': 'critical',
            'command_injection': 'critical',
            'xss': 'high',
            'path_traversal': 'high'
        }
        return severity_map.get(attack_type, 'medium')
    
    def _generate_statistics(self, logs_analyzed: List[Dict]) -> Dict[str, Any]:
        """Generate statistics from analyzed logs"""
        total_issues = sum(len(log.get("issues", [])) for log in logs_analyzed)
        
        # Count by type
        issue_types = Counter()
        severity_counts = Counter()
        
        for log in logs_analyzed:
            for issue in log.get("issues", []):
                issue_types[issue["type"]] += 1
                severity_counts[issue["severity"]] += 1
        
        return {
            "total_issues": total_issues,
            "by_type": dict(issue_types),
            "by_severity": dict(severity_counts)
        }
    
    async def _get_ai_insights(self, results: Dict[str, Any]) -> str:
        """Get AI-powered insights using Ollama"""
        try:
            # Prepare prompt for Ollama
            prompt = f"""You are a security expert analyzing web server logs. 

I found {results['statistics']['total_issues']} potential security issues in the logs:

By Type: {results['statistics']['by_type']}
By Severity: {results['statistics']['by_severity']}

Top 5 issues:
{self._format_top_issues(results['security_issues'][:5])}

Please provide:
1. A brief assessment of the severity (2-3 sentences)
2. Top 3 recommended actions to address these issues
3. Whether this indicates an active attack or just probing

Keep your response concise and actionable (max 200 words)."""

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.ollama_host}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data.get("response", "AI analysis unavailable")
                else:
                    return "AI analysis failed: Ollama service error"
                    
        except Exception as e:
            return f"AI analysis failed: {str(e)}"
    
    def _format_top_issues(self, issues: List[Dict]) -> str:
        """Format issues for AI prompt"""
        formatted = []
        for i, issue in enumerate(issues, 1):
            formatted.append(
                f"{i}. {issue['type'].upper()} (severity: {issue['severity']})\n"
                f"   Pattern: {issue['pattern']}\n"
                f"   Excerpt: {issue['excerpt'][:100]}..."
            )
        return "\n\n".join(formatted)
