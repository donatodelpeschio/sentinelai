import React, { useState, useEffect } from 'react';
import { Shield, FolderOpen, Play, CheckCircle, AlertTriangle, XCircle, Database, Eye, Download } from 'lucide-react';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

function App() {
  const [projectPath, setProjectPath] = useState('');
  const [analysisTypes, setAnalysisTypes] = useState(['security', 'logs']);
  const [ollamaModel, setOllamaModel] = useState('llama3.2');
  const [availableModels, setAvailableModels] = useState([]);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [taskId, setTaskId] = useState(null);
  const [analysisStatus, setAnalysisStatus] = useState(null);
  const [systemHealth, setSystemHealth] = useState(null);

  // Check system health on mount
  useEffect(() => {
    checkHealth();
    fetchModels();
  }, []);

  // Poll for analysis status
  useEffect(() => {
    if (taskId && isAnalyzing) {
      const interval = setInterval(() => {
        fetchAnalysisStatus(taskId);
      }, 2000);
      return () => clearInterval(interval);
    }
  }, [taskId, isAnalyzing]);

  const checkHealth = async () => {
    try {
      const response = await fetch(`${API_URL}/health`);
      const data = await response.json();
      setSystemHealth(data);
    } catch (error) {
      console.error('Health check failed:', error);
    }
  };

  const fetchModels = async () => {
    try {
      const response = await fetch(`${API_URL}/ollama/models`);
      const data = await response.json();
      if (data.models) {
        setAvailableModels(data.models.map(m => m.name));
      }
    } catch (error) {
      console.error('Failed to fetch models:', error);
    }
  };

  const startAnalysis = async () => {
    if (!projectPath) {
      alert('Please enter a project path');
      return;
    }

    setIsAnalyzing(true);
    setAnalysisStatus(null);

    try {
      const response = await fetch(`${API_URL}/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          project_path: projectPath,
          analysis_types: analysisTypes,
          ollama_model: ollamaModel
        })
      });

      const data = await response.json();
      setTaskId(data.task_id);
    } catch (error) {
      console.error('Failed to start analysis:', error);
      setIsAnalyzing(false);
      alert('Failed to start analysis: ' + error.message);
    }
  };

  const fetchAnalysisStatus = async (id) => {
    try {
      const response = await fetch(`${API_URL}/analyze/${id}`);
      const data = await response.json();
      setAnalysisStatus(data);

      if (data.status === 'completed' || data.status === 'failed') {
        setIsAnalyzing(false);
      }
    } catch (error) {
      console.error('Failed to fetch status:', error);
    }
  };

  const downloadReport = async () => {
    if (!taskId) return;
    window.open(`${API_URL}/reports/${taskId}`, '_blank');
  };

  const toggleAnalysisType = (type) => {
    if (analysisTypes.includes(type)) {
      setAnalysisTypes(analysisTypes.filter(t => t !== type));
    } else {
      setAnalysisTypes([...analysisTypes, type]);
    }
  };

  return (
    <div style={{ minHeight: '100vh', padding: '2rem' }}>
      <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
        {/* Header */}
        <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '1rem', marginBottom: '1rem' }}>
            <Shield size={48} color="#fff" />
            <h1 style={{ fontSize: '3rem', color: '#fff', fontWeight: 'bold' }}>SentinelAI</h1>
          </div>
          <p style={{ fontSize: '1.2rem', color: 'rgba(255,255,255,0.9)' }}>
            AI-Powered Code Security & Log Analysis
          </p>
        </div>

        {/* System Health */}
        {systemHealth && (
          <div style={{
            background: 'rgba(255,255,255,0.1)',
            backdropFilter: 'blur(10px)',
            borderRadius: '12px',
            padding: '1rem',
            marginBottom: '2rem',
            border: '1px solid rgba(255,255,255,0.2)'
          }}>
            <div style={{ display: 'flex', gap: '2rem', color: '#fff' }}>
              <div>
                <strong>API:</strong> {systemHealth.services?.api === 'healthy' ? '✅' : '❌'}
              </div>
              <div>
                <strong>Ollama:</strong> {systemHealth.services?.ollama === 'healthy' ? '✅' : '❌'}
              </div>
            </div>
          </div>
        )}

        {/* Main Card */}
        <div style={{
          background: 'rgba(255,255,255,0.95)',
          borderRadius: '16px',
          padding: '2rem',
          boxShadow: '0 20px 60px rgba(0,0,0,0.3)'
        }}>
          {/* Project Path Input */}
          <div style={{ marginBottom: '1.5rem' }}>
            <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '600', color: '#333' }}>
              <FolderOpen size={20} style={{ display: 'inline', marginRight: '0.5rem' }} />
              Project Path
            </label>
            <input
              type="text"
              value={projectPath}
              onChange={(e) => setProjectPath(e.target.value)}
              placeholder="/path/to/your/project"
              style={{
                width: '100%',
                padding: '0.75rem',
                border: '2px solid #ddd',
                borderRadius: '8px',
                fontSize: '1rem'
              }}
            />
            <small style={{ color: '#666', display: 'block', marginTop: '0.5rem' }}>
              This path will be mounted as /analysis in the Docker container
            </small>
          </div>

          {/* Analysis Types */}
          <div style={{ marginBottom: '1.5rem' }}>
            <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '600', color: '#333' }}>
              Analysis Types
            </label>
            <div style={{ display: 'flex', gap: '1rem' }}>
              <label style={{ display: 'flex', alignItems: 'center', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={analysisTypes.includes('security')}
                  onChange={() => toggleAnalysisType('security')}
                  style={{ marginRight: '0.5rem' }}
                />
                🔒 Security Analysis
              </label>
              <label style={{ display: 'flex', alignItems: 'center', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={analysisTypes.includes('logs')}
                  onChange={() => toggleAnalysisType('logs')}
                  style={{ marginRight: '0.5rem' }}
                />
                📋 Log Analysis
              </label>
            </div>
          </div>

          {/* Ollama Model Selection */}
          <div style={{ marginBottom: '1.5rem' }}>
            <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '600', color: '#333' }}>
              <Database size={20} style={{ display: 'inline', marginRight: '0.5rem' }} />
              AI Model
            </label>
            <select
              value={ollamaModel}
              onChange={(e) => setOllamaModel(e.target.value)}
              style={{
                padding: '0.75rem',
                border: '2px solid #ddd',
                borderRadius: '8px',
                fontSize: '1rem',
                minWidth: '200px'
              }}
            >
              <option value="llama3.2">Llama 3.2</option>
              <option value="codellama">CodeLlama</option>
              <option value="mistral">Mistral</option>
              {availableModels.map(model => (
                <option key={model} value={model}>{model}</option>
              ))}
            </select>
          </div>

          {/* Start Analysis Button */}
          <button
            onClick={startAnalysis}
            disabled={isAnalyzing || analysisTypes.length === 0}
            style={{
              width: '100%',
              padding: '1rem',
              background: isAnalyzing ? '#ccc' : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              color: '#fff',
              border: 'none',
              borderRadius: '8px',
              fontSize: '1.1rem',
              fontWeight: 'bold',
              cursor: isAnalyzing ? 'not-allowed' : 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '0.5rem'
            }}
          >
            {isAnalyzing ? (
              <>⏳ Analyzing...</>
            ) : (
              <>
                <Play size={20} />
                Start Analysis
              </>
            )}
          </button>

          {/* Analysis Status */}
          {analysisStatus && (
            <div style={{
              marginTop: '2rem',
              padding: '1.5rem',
              background: '#f8f9fa',
              borderRadius: '8px',
              border: '2px solid #e9ecef'
            }}>
              <h3 style={{ marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <Eye size={24} />
                Analysis Status
              </h3>

              {/* Progress Bar */}
              <div style={{
                width: '100%',
                height: '8px',
                background: '#e9ecef',
                borderRadius: '4px',
                overflow: 'hidden',
                marginBottom: '1rem'
              }}>
                <div style={{
                  width: `${analysisStatus.progress || 0}%`,
                  height: '100%',
                  background: 'linear-gradient(90deg, #667eea 0%, #764ba2 100%)',
                  transition: 'width 0.3s ease'
                }} />
              </div>

              <div style={{ marginBottom: '1rem' }}>
                <strong>Status:</strong>{' '}
                {analysisStatus.status === 'completed' && <span style={{ color: '#28a745' }}>✅ Completed</span>}
                {analysisStatus.status === 'running' && <span style={{ color: '#ffc107' }}>⏳ Running</span>}
                {analysisStatus.status === 'failed' && <span style={{ color: '#dc3545' }}>❌ Failed</span>}
                {analysisStatus.status === 'queued' && <span style={{ color: '#6c757d' }}>⏸️ Queued</span>}
              </div>

              <div>
                <strong>Progress:</strong> {analysisStatus.progress || 0}%
              </div>

              {/* Results */}
              {analysisStatus.result && (
                <div style={{ marginTop: '1.5rem' }}>
                  <h4 style={{ marginBottom: '0.5rem' }}>Results Summary:</h4>
                  
                  {/* Security Results */}
                  {analysisStatus.result.analyses?.security && (
                    <div style={{
                      padding: '1rem',
                      background: '#fff',
                      borderRadius: '6px',
                      marginBottom: '1rem',
                      border: '1px solid #dee2e6'
                    }}>
                      <h5 style={{ marginBottom: '0.5rem', color: '#667eea' }}>🔒 Security Analysis</h5>
                      <p><strong>Files scanned:</strong> {analysisStatus.result.analyses.security.total_files_scanned}</p>
                      <p><strong>Vulnerabilities found:</strong> {analysisStatus.result.analyses.security.statistics?.total_vulnerabilities || 0}</p>
                      {analysisStatus.result.analyses.security.ai_recommendations && (
                        <div style={{ marginTop: '0.5rem', padding: '0.75rem', background: '#f8f9fa', borderRadius: '4px', fontSize: '0.9rem' }}>
                          <strong>AI Recommendations:</strong>
                          <p style={{ marginTop: '0.5rem', whiteSpace: 'pre-wrap' }}>
                            {analysisStatus.result.analyses.security.ai_recommendations}
                          </p>
                        </div>
                      )}
                    </div>
                  )}

                  {/* Log Results */}
                  {analysisStatus.result.analyses?.logs && (
                    <div style={{
                      padding: '1rem',
                      background: '#fff',
                      borderRadius: '6px',
                      marginBottom: '1rem',
                      border: '1px solid #dee2e6'
                    }}>
                      <h5 style={{ marginBottom: '0.5rem', color: '#764ba2' }}>📋 Log Analysis</h5>
                      <p><strong>Log files found:</strong> {analysisStatus.result.analyses.logs.total_logs_found}</p>
                      <p><strong>Security issues:</strong> {analysisStatus.result.analyses.logs.statistics?.total_issues || 0}</p>
                      {analysisStatus.result.analyses.logs.ai_insights && (
                        <div style={{ marginTop: '0.5rem', padding: '0.75rem', background: '#f8f9fa', borderRadius: '4px', fontSize: '0.9rem' }}>
                          <strong>AI Insights:</strong>
                          <p style={{ marginTop: '0.5rem', whiteSpace: 'pre-wrap' }}>
                            {analysisStatus.result.analyses.logs.ai_insights}
                          </p>
                        </div>
                      )}
                    </div>
                  )}

                  {/* Download Report Button */}
                  <button
                    onClick={downloadReport}
                    style={{
                      padding: '0.75rem 1.5rem',
                      background: '#28a745',
                      color: '#fff',
                      border: 'none',
                      borderRadius: '6px',
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.5rem',
                      fontSize: '1rem'
                    }}
                  >
                    <Download size={20} />
                    Download Full Report (JSON)
                  </button>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Footer */}
        <div style={{ textAlign: 'center', marginTop: '2rem', color: 'rgba(255,255,255,0.8)' }}>
          <p>
            Made with ❤️ by <a href="https://www.donatodelpeschio.it" target="_blank" style={{ textDecoration: 'none', color: 'inherit' }}>Donato del Peschio</a> | Open Source (MIT License)
          </p>
        </div>
      </div>
    </div>
  );
}

export default App;
