"""
Security Analyzer Module
Analyzes code for security vulnerabilities and best practices
"""

import os
import re
import httpx
from pathlib import Path
from typing import Dict, List, Any


class SecurityAnalyzer:
    """Analyzer for code security issues"""
    
    def __init__(self, ollama_host: str, model: str = "llama3.2"):
        self.ollama_host = ollama_host
        self.model = model
        
        # Security patterns to detect
        self.security_patterns = {
            'hardcoded_secrets': [
                (r'password\s*=\s*["\'][^"\']+["\']', 'Hardcoded password'),
                (r'api[_-]?key\s*=\s*["\'][^"\']+["\']', 'Hardcoded API key'),
                (r'secret\s*=\s*["\'][^"\']+["\']', 'Hardcoded secret'),
                (r'token\s*=\s*["\'][^"\']+["\']', 'Hardcoded token'),
            ],
            'unsafe_functions': [
                (r'\beval\s*\(', 'Use of eval() - code injection risk'),
                (r'\bexec\s*\(', 'Use of exec() - code injection risk'),
                (r'mysql_query\s*\(', 'Deprecated mysql_query - use prepared statements'),
                (r'SELECT.*\$_(?:GET|POST|REQUEST)', 'Potential SQL injection'),
            ],
            'insecure_crypto': [
                (r'\bmd5\s*\(', 'MD5 is cryptographically broken'),
                (r'\bsha1\s*\(', 'SHA1 is weak, use SHA256+'),
                (r'Random\(\)', 'Use cryptographically secure random'),
            ],
            'file_operations': [
                (r'file_get_contents\s*\(\s*\$_', 'Arbitrary file read vulnerability'),
                (r'include\s*\(\s*\$_', 'File inclusion vulnerability'),
                (r'require\s*\(\s*\$_', 'File inclusion vulnerability'),
            ]
        }
        
        # Code file extensions to analyze
        self.code_extensions = {
            '.py', '.js', '.ts', '.php', '.java', '.rb', '.go', 
            '.cs', '.cpp', '.c', '.h', '.swift', '.kt'
        }
    
    async def analyze(self, project_path: str) -> Dict[str, Any]:
        """Analyze code files for security issues"""
        results = {
            "total_files_scanned": 0,
            "files_with_issues": 0,
            "vulnerabilities": [],
            "statistics": {},
            "ai_recommendations": ""
        }
        
        # Find code files
        code_files = self._find_code_files(project_path)
        results["total_files_scanned"] = len(code_files)
        
        if not code_files:
            results["ai_recommendations"] = "No code files found to analyze."
            return results
        
        # Analyze each file
        files_analyzed = []
        for code_file in code_files[:50]:  # Limit to first 50 files
            file_issues = self._analyze_file(code_file)
            if file_issues:
                results["vulnerabilities"].extend(file_issues)
                if code_file not in files_analyzed:
                    files_analyzed.append(code_file)
        
        results["files_with_issues"] = len(files_analyzed)
        
        # Generate statistics
        results["statistics"] = self._generate_statistics(results["vulnerabilities"])
        
        # Get AI recommendations
        if results["vulnerabilities"]:
            results["ai_recommendations"] = await self._get_ai_recommendations(results)
        else:
            results["ai_recommendations"] = "No obvious security issues detected. Good job!"
        
        return results
    
    def _find_code_files(self, project_path: str) -> List[Path]:
        """Find code files in the project"""
        code_files = []
        
        for root, dirs, files in os.walk(project_path):
            # Skip common directories to ignore
            dirs[:] = [d for d in dirs if d not in [
                '.git', 'node_modules', 'vendor', '__pycache__', 
                '.venv', 'venv', 'dist', 'build', '.next'
            ]]
            
            for file in files:
                file_path = Path(root) / file
                if file_path.suffix.lower() in self.code_extensions:
                    code_files.append(file_path)
        
        return code_files
    
    def _analyze_file(self, file_path: Path) -> List[Dict[str, Any]]:
        """Analyze a single file for security issues"""
        issues = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                
                for line_num, line in enumerate(lines, 1):
                    # Check against all security patterns
                    for category, patterns in self.security_patterns.items():
                        for pattern, description in patterns:
                            if re.search(pattern, line, re.IGNORECASE):
                                issues.append({
                                    "file": str(file_path),
                                    "line": line_num,
                                    "category": category,
                                    "severity": self._get_severity(category),
                                    "description": description,
                                    "code_snippet": line.strip()[:100]
                                })
        
        except Exception as e:
            # Skip files that can't be read
            pass
        
        return issues
    
    def _get_severity(self, category: str) -> str:
        """Determine severity based on category"""
        severity_map = {
            'hardcoded_secrets': 'critical',
            'unsafe_functions': 'high',
            'insecure_crypto': 'medium',
            'file_operations': 'high'
        }
        return severity_map.get(category, 'low')
    
    def _generate_statistics(self, vulnerabilities: List[Dict]) -> Dict[str, Any]:
        """Generate statistics from vulnerabilities"""
        from collections import Counter
        
        categories = Counter(v['category'] for v in vulnerabilities)
        severities = Counter(v['severity'] for v in vulnerabilities)
        
        return {
            "total_vulnerabilities": len(vulnerabilities),
            "by_category": dict(categories),
            "by_severity": dict(severities),
            "unique_files": len(set(v['file'] for v in vulnerabilities))
        }
    
    async def _get_ai_recommendations(self, results: Dict[str, Any]) -> str:
        """Get AI-powered security recommendations"""
        try:
            # Prepare prompt
            prompt = f"""You are a senior security engineer reviewing code vulnerabilities.

Analysis Summary:
- Total vulnerabilities: {results['statistics']['total_vulnerabilities']}
- Files affected: {results['statistics']['unique_files']}
- By category: {results['statistics']['by_category']}
- By severity: {results['statistics']['by_severity']}

Top 3 vulnerabilities:
{self._format_top_vulnerabilities(results['vulnerabilities'][:3])}

Please provide:
1. Priority ranking of what to fix first (3-4 items)
2. Quick wins that can be fixed immediately
3. One architectural recommendation to improve overall security

Keep it concise and developer-friendly (max 250 words)."""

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
                    return data.get("response", "AI recommendations unavailable")
                else:
                    return "AI recommendations failed: Ollama service error"
                    
        except Exception as e:
            return f"AI recommendations failed: {str(e)}"
    
    def _format_top_vulnerabilities(self, vulnerabilities: List[Dict]) -> str:
        """Format vulnerabilities for AI prompt"""
        formatted = []
        for i, vuln in enumerate(vulnerabilities, 1):
            formatted.append(
                f"{i}. {vuln['description']} ({vuln['severity']})\n"
                f"   File: {vuln['file']}:{vuln['line']}\n"
                f"   Code: {vuln['code_snippet']}"
            )
        return "\n\n".join(formatted)
