import { useState } from 'react';

interface Props {
  result: string;
  onResultChange: (text: string) => void;
  onExportPdf: () => void;
  loading: boolean;
}

export default function ResultPanel({ result, onResultChange, onExportPdf, loading }: Props) {
  const [copied, setCopied] = useState(false);

  async function handleCopy() {
    await navigator.clipboard.writeText(result);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  return (
    <div className="result-panel">
      <div className="result-toolbar">
        <span className="char-count">{result.length.toLocaleString()} characters</span>
        <div className="result-actions">
          <button className="btn-secondary" onClick={handleCopy} disabled={loading}>
            {copied ? 'Copied!' : 'Copy to Clipboard'}
          </button>
          <button className="btn-primary" onClick={onExportPdf} disabled={loading}>
            Download PDF
          </button>
        </div>
      </div>
      <textarea
        className="text-input textarea result-textarea"
        value={result}
        onChange={e => onResultChange(e.target.value)}
        disabled={loading}
        rows={24}
      />
    </div>
  );
}
