import { useState } from 'react';
import { tailorResume, exportPdf } from './api';
import { useSettings } from './hooks/useSettings';
import SettingsPanel from './components/SettingsPanel';
import ResumeUpload from './components/ResumeUpload';
import JobInput from './components/JobInput';
import ResultPanel from './components/ResultPanel';
import './App.css';

interface JobData {
  url?: string;
  text?: string;
}

export default function App() {
  const { settings, updateSettings } = useSettings();
  const [settingsOpen, setSettingsOpen] = useState(false);

  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [jobData, setJobData] = useState<JobData | null>(null);
  const [result, setResult] = useState('');
  const [styleBlocks, setStyleBlocks] = useState<object[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Both inputs must be filled before allowing tailoring
  const canTailor = Boolean(resumeFile) && Boolean(jobData);

  function handleResumeUpload(file: File) {
    setResumeFile(file);
  }

  function handleJobReady(data: JobData | null) {
    setJobData(data);
  }

  async function handleTailor() {
    if (!resumeFile || !jobData) return;
    setLoading(true);
    setError('');

    try {
      const form = new FormData();
      form.append('resume_file', resumeFile);
      form.append('provider', settings.provider);
      if (settings.apiKey) form.append('api_key', settings.apiKey);
      if (settings.model) form.append('model', settings.model);
      if (jobData.url) form.append('job_url', jobData.url);
      if (jobData.text) form.append('job_text', jobData.text);

      const data = await tailorResume(form);
      setResult(data.tailored_resume);
      setStyleBlocks(data.style_blocks ?? []);
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        'Something went wrong. Is the backend running?';
      setError(msg);
    } finally {
      setLoading(false);
    }
  }

  async function handleExportPdf() {
    if (!result) return;
    try {
      const blob = await exportPdf(result, styleBlocks);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'tailored_resume.pdf';
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      setError('PDF export failed.');
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1 className="app-title">Resume Tailor</h1>
        <button className="icon-btn gear-btn" onClick={() => setSettingsOpen(true)} title="Settings">
          ⚙
        </button>
      </header>

      <SettingsPanel
        open={settingsOpen}
        onClose={() => setSettingsOpen(false)}
        settings={settings}
        onSave={updateSettings}
      />

      <main className="app-main">
        {error && (
          <div className="error-banner">
            <span>{error}</span>
            <button className="icon-btn" onClick={() => setError('')}>✕</button>
          </div>
        )}

        {/* Side-by-side input panels */}
        <div className="inputs-row">
          <section className="card">
            <h2 className="card-title">Your Resume</h2>
            <ResumeUpload onUpload={handleResumeUpload} uploaded={resumeFile} />
          </section>

          <section className="card">
            <h2 className="card-title">Job Posting</h2>
            <JobInput onJobReady={handleJobReady} />
          </section>
        </div>

        {/* Single action trigger */}
        <div className="tailor-action">
          <p className="provider-badge">
            Using: <strong>{settings.provider}</strong>
            {settings.model ? ` (${settings.model})` : ''}
          </p>
          <button
            className="btn-primary btn-large"
            onClick={handleTailor}
            disabled={!canTailor || loading}
            title={!canTailor ? 'Upload a resume and provide a job posting first' : undefined}
          >
            {loading ? 'Tailoring…' : 'Tailor Resume'}
          </button>
        </div>

        {/* Loading indicator */}
        {loading && (
          <div className="loading-state">
            <div className="spinner" />
            <p>Tailoring your resume — this may take a minute…</p>
          </div>
        )}

        {/* Result panel — appears below inputs once tailoring completes */}
        {result && !loading && (
          <section className="card result-card">
            <h2 className="card-title">Tailored Resume</h2>
            <ResultPanel
              result={result}
              onResultChange={setResult}
              onExportPdf={handleExportPdf}
              loading={loading}
            />
          </section>
        )}
      </main>
    </div>
  );
}
