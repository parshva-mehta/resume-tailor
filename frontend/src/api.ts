import axios from 'axios';

const api = axios.create({ baseURL: 'http://localhost:8000' });

export async function tailorResume(formData: FormData): Promise<{ tailored_resume: string; style_blocks: object[] }> {
  const res = await api.post('/api/tailor', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return res.data;
}

export async function exportPdf(text: string, style_blocks?: object[]): Promise<Blob> {
  const res = await api.post('/api/export-pdf', { text, style_blocks }, { responseType: 'blob' });
  return res.data;
}

export async function checkHealth(): Promise<{ status: string; ollama_available: boolean }> {
  const res = await api.get('/api/health');
  return res.data;
}
