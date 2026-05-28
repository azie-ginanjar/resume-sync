import { useEffect, useState } from 'react';
import { Check, Loader2 } from 'lucide-react';
import { ApiClient } from '../api/client';
import { useAppStore } from '../store/useAppStore';
import './ProcessingState.css';

export function ProcessingState() {
  const { taskId, setCurrentView, setDocumentPayload } = useAppStore();
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!taskId) return;

    let intervalId: ReturnType<typeof setInterval>;

    const poll = async () => {
      try {
        const response = await ApiClient.pollTaskStatus(taskId);
        
        if (response.status === 'completed' && response.result) {
          clearInterval(intervalId);
          setDocumentPayload(response.result);
          setCurrentView('REVIEW');
        } else if (response.status === 'failed') {
          clearInterval(intervalId);
          setError(response.error || 'The AI pipeline failed.');
        } else {
          setProgress(response.progress || 10);
        }
      } catch (err: any) {
        clearInterval(intervalId);
        setError(err.message || 'Failed to communicate with the server.');
      }
    };

    intervalId = setInterval(poll, 2000);
    poll(); // Initial call

    return () => clearInterval(intervalId);
  }, [taskId, setCurrentView, setDocumentPayload]);

  const steps = [
    { label: 'Parsing Document', threshold: 10 },
    { label: 'Matchmaking via AI', threshold: 40 },
    { label: 'Drafting Cover Letter & Bullet Points', threshold: 70 },
  ];

  return (
    <div className="processing-state glass-panel">
      {error ? (
        <div style={{ color: '#ef4444' }}>
          <h2>Pipeline Failed</h2>
          <p>{error}</p>
          <button className="btn btn-outline" style={{ marginTop: '1rem' }} onClick={() => setCurrentView('UPLOAD')}>
            Go Back
          </button>
        </div>
      ) : (
        <>
          <div className="spinner"></div>
          <h2><span className="gradient-text">Tailoring in Progress</span></h2>
          <p style={{ color: 'var(--color-text-muted)' }}>This usually takes about 30 seconds.</p>

          <div className="progress-steps">
            {steps.map((step, index) => {
              const isCompleted = progress > step.threshold;
              // Active if we are at or above this threshold but below the next
              const nextThreshold = steps[index + 1]?.threshold || 100;
              const isActive = progress >= step.threshold && progress < nextThreshold;

              return (
                <div key={index} className={`step ${isActive ? 'active' : ''} ${isCompleted && !isActive ? 'completed' : ''}`}>
                  <div className="step-icon">
                    {isCompleted && !isActive ? <Check size={14} /> : (isActive ? <Loader2 size={14} className="animate-spin" /> : null)}
                  </div>
                  <span>{step.label}</span>
                </div>
              );
            })}
          </div>
        </>
      )}
    </div>
  );
}
