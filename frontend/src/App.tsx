import { useAppStore } from './store/useAppStore';
import { UploadDashboard } from './components/UploadDashboard';
import { ProcessingState } from './components/ProcessingState';
import { ReviewEditor } from './components/ReviewEditor';

function App() {
  const { currentView, creditBalance } = useAppStore();

  return (
    <div className="app-container">
      {/* Top Navigation Bar */}
      <nav style={{ 
        width: '100%', 
        padding: '1rem 2rem', 
        display: 'flex', 
        justifyContent: 'space-between', 
        alignItems: 'center',
        borderBottom: '1px solid var(--color-border)',
        alignSelf: 'flex-start'
      }}>
        <div style={{ fontWeight: 'bold', fontSize: '1.2rem' }} className="gradient-text">CV Tailor</div>
        <div style={{ fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>
          Credits Available: <strong style={{ color: 'var(--color-accent-cyan)' }}>{creditBalance}</strong>
        </div>
      </nav>

      {/* Main View Area */}
      <main style={{ flex: 1, width: '100%', display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
        {currentView === 'UPLOAD' && <UploadDashboard />}
        {currentView === 'PROCESSING' && <ProcessingState />}
        {currentView === 'REVIEW' && <ReviewEditor />}
      </main>
    </div>
  );
}

export default App;
