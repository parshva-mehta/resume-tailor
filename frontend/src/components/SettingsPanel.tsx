import { useState } from 'react';
import type { Provider, Settings } from '../hooks/useSettings';

interface Props {
  open: boolean;
  onClose: () => void;
  settings: Settings;
  onSave: (s: Partial<Settings>) => void;
}

const PROVIDERS: { value: Provider; label: string; defaultModel: string }[] = [
  { value: 'ollama', label: 'Ollama (Local)', defaultModel: 'qwen2.5:14b' },
  { value: 'claude', label: 'Claude API', defaultModel: 'claude-sonnet-4-6' },
  { value: 'openai', label: 'OpenAI', defaultModel: 'gpt-4o' },
];

export default function SettingsPanel({ open, onClose, settings, onSave }: Props) {
  const [provider, setProvider] = useState<Provider>(settings.provider);
  const [apiKey, setApiKey] = useState(settings.apiKey);
  const [model, setModel] = useState(settings.model);
  const [showKey, setShowKey] = useState(false);

  const defaultModel = PROVIDERS.find(p => p.value === provider)?.defaultModel ?? '';

  function handleSave() {
    onSave({ provider, apiKey, model });
    onClose();
  }

  if (!open) return null;

  return (
    <div className="settings-overlay" onClick={onClose}>
      <div className="settings-panel" onClick={e => e.stopPropagation()}>
        <div className="settings-header">
          <h2>Settings</h2>
          <button className="icon-btn" onClick={onClose}>✕</button>
        </div>

        <div className="settings-body">
          <label className="settings-label">AI Provider</label>
          <div className="provider-list">
            {PROVIDERS.map(p => (
              <label key={p.value} className={`provider-option ${provider === p.value ? 'active' : ''}`}>
                <input
                  type="radio"
                  name="provider"
                  value={p.value}
                  checked={provider === p.value}
                  onChange={() => setProvider(p.value)}
                />
                {p.label}
              </label>
            ))}
          </div>

          {provider !== 'ollama' && (
            <div className="settings-field">
              <label className="settings-label">API Key</label>
              <div className="key-input-row">
                <input
                  type={showKey ? 'text' : 'password'}
                  value={apiKey}
                  onChange={e => setApiKey(e.target.value)}
                  placeholder={`Enter your ${provider === 'claude' ? 'Anthropic' : 'OpenAI'} API key`}
                  className="text-input"
                />
                <button className="icon-btn" onClick={() => setShowKey(v => !v)}>
                  {showKey ? '🙈' : '👁'}
                </button>
              </div>
              <p className="settings-note">API keys are stored in your browser only.</p>
            </div>
          )}

          <div className="settings-field">
            <label className="settings-label">Model Override <span className="optional">(optional)</span></label>
            <input
              type="text"
              value={model}
              onChange={e => setModel(e.target.value)}
              placeholder={`Default: ${defaultModel}`}
              className="text-input"
            />
          </div>
        </div>

        <div className="settings-footer">
          <button className="btn-primary" onClick={handleSave}>Save Settings</button>
        </div>
      </div>
    </div>
  );
}
