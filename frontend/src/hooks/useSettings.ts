import { useState } from 'react';

export type Provider = 'ollama' | 'claude' | 'openai';

export interface Settings {
  provider: Provider;
  apiKey: string;
  model: string;
}

const STORAGE_KEY = 'resume-tailor-settings';

function loadSettings(): Settings {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) return JSON.parse(raw);
  } catch {}
  return { provider: 'ollama', apiKey: '', model: '' };
}

export function useSettings() {
  const [settings, setSettings] = useState<Settings>(loadSettings);

  function updateSettings(next: Partial<Settings>) {
    setSettings(prev => {
      const merged = { ...prev, ...next };
      localStorage.setItem(STORAGE_KEY, JSON.stringify(merged));
      return merged;
    });
  }

  return { settings, updateSettings };
}
