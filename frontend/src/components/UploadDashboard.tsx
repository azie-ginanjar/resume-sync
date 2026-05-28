import React, { useState, useRef } from 'react';
import { UploadCloud, FileText, Sparkles } from 'lucide-react';
import { ApiClient } from '../api/client';
import { useAppStore } from '../store/useAppStore';
import './UploadDashboard.css';

export function UploadDashboard() {
  const [file, setFile] = useState<File | null>(null);
  const [jd, setJd] = useState('');
  const [isDragging, setIsDragging] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const { setTaskId, setCurrentView } = useAppStore();

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      setFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      setFile(e.target.files[0]);
    }
  };

  const handleGenerate = async () => {
    if (!file || !jd.trim()) return;

    setIsLoading(true);
    setError(null);

    try {
      const response = await ApiClient.generateTailoredCV(file, jd);
      setTaskId(response.task_id);
      setCurrentView('PROCESSING');
    } catch (err: any) {
      setError(err.message || 'An error occurred while dispatching the task.');
      setIsLoading(false);
    }
  };

  return (
    <div className="upload-dashboard">
      <div className="dashboard-header">
        <h1 className="gradient-text">Tailor Your CV</h1>
        <p>Upload your resume and paste a job description. Our AI will handle the rest.</p>
      </div>

      <div className="split-layout">
        {/* Left Panel: CV Upload */}
        <div className="panel-section glass-panel" style={{ padding: '1.5rem' }}>
          <h2><UploadCloud size={20} className="gradient-text" /> Upload Resume</h2>
          <div 
            className={`drop-zone ${isDragging ? 'active' : ''}`}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
          >
            <input 
              type="file" 
              ref={fileInputRef} 
              className="file-input" 
              accept=".pdf,.docx"
              onChange={handleFileSelect}
            />
            <FileText size={48} color={file ? "var(--color-accent-cyan)" : "var(--color-text-muted)"} />
            {file ? (
              <p style={{ color: 'var(--color-text-primary)' }}>{file.name}</p>
            ) : (
              <p>Drag & drop your PDF or DOCX here,<br/>or click to browse</p>
            )}
          </div>
        </div>

        {/* Right Panel: JD Paste */}
        <div className="panel-section glass-panel" style={{ padding: '1.5rem' }}>
          <h2><FileText size={20} className="gradient-text" /> Job Description</h2>
          <textarea 
            className="textarea-field jd-textarea" 
            placeholder="Paste the target job description here..."
            value={jd}
            onChange={(e) => setJd(e.target.value)}
          />
        </div>
      </div>

      {error && <div style={{ color: '#ef4444', textAlign: 'center' }}>{error}</div>}

      <div className="action-bar">
        <button 
          className="btn btn-primary" 
          onClick={handleGenerate}
          disabled={!file || !jd.trim() || isLoading}
        >
          <Sparkles size={20} />
          {isLoading ? 'Initializing...' : 'Generate ATS CV'}
        </button>
      </div>
    </div>
  );
}
