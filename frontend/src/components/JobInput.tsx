import { useState } from 'react';

interface Props {
  onJobReady: (data: { url?: string; text?: string } | null) => void;
}

type Mode = 'url' | 'text';

export default function JobInput({ onJobReady }: Props) {
  const [mode, setMode] = useState<Mode>('url');
  const [url, setUrl] = useState('');
  const [text, setText] = useState('');

  function switchMode(next: Mode) {
    setMode(next);
    // Re-evaluate job data based on the new mode and existing values
    if (next === 'url') {
      onJobReady(url.trim() ? { url: url.trim() } : null);
    } else {
      onJobReady(text.trim() ? { text: text.trim() } : null);
    }
  }

  function handleUrlChange(value: string) {
    setUrl(value);
    onJobReady(value.trim() ? { url: value.trim() } : null);
  }

  function handleTextChange(value: string) {
    setText(value);
    onJobReady(value.trim() ? { text: value.trim() } : null);
  }

  return (
    <div className="job-input">
      <div className="mode-toggle">
        <button
          className={`mode-btn ${mode === 'url' ? 'active' : ''}`}
          onClick={() => switchMode('url')}
        >
          URL
        </button>
        <button
          className={`mode-btn ${mode === 'text' ? 'active' : ''}`}
          onClick={() => switchMode('text')}
        >
          Paste text
        </button>
      </div>

      {mode === 'url' ? (
        <input
          type="url"
          className="text-input"
          value={url}
          onChange={e => handleUrlChange(e.target.value)}
          placeholder="https://jobs.example.com/position/123"
        />
      ) : (
        <textarea
          className="text-input textarea"
          value={text}
          onChange={e => handleTextChange(e.target.value)}
          placeholder="Paste the full job description here..."
          rows={8}
        />
      )}
    </div>
  );
}
