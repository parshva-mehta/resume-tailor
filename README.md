# Resume Tailor

A webapp that takes a PDF resume and a job posting (URL or pasted text) and uses an LLM to tailor your resume to the job.

## Project Structure

```
resume-tailor/
├── backend/         # Python FastAPI
│   ├── main.py
│   ├── resume_parser.py
│   ├── job_scraper.py
│   ├── llm.py
│   ├── pdf_export.py
│   └── requirements.txt
├── frontend/        # React + Vite + TypeScript
│   ├── src/
│   └── package.json
└── README.md
```

## Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **Ollama** installed and running -- [https://ollama.com](https://ollama.com)

## Installation

### Backend

```bash
cd backend
pip install -r requirements.txt
```

### Frontend

```bash
cd frontend
npm install
```

## Setup Ollama

Install Ollama from [https://ollama.com](https://ollama.com), then pull the default model:

```bash
ollama pull qwen2.5:14b
```

The default local model is **qwen2.5:14b**. With an RTX 5080, inference runs fast with no issues.

## Running the App

### Start the backend

```bash
cd backend
python main.py
```

Runs on [http://localhost:8000](http://localhost:8000).

### Start the frontend

```bash
cd frontend
npm run dev
```

Runs on [http://localhost:5173](http://localhost:5173).

## Usage

1. **Upload your resume** -- drag and drop or select a PDF file.
2. **Provide a job posting** -- paste the job description text or enter the job posting URL.
3. **Click "Tailor Resume"** -- the LLM rewrites your resume to match the job requirements and produces a downloadable PDF.

## Settings

Click the gear icon to open the Settings panel. From there you can switch between AI providers:

- **Ollama** (local, default) -- no API key needed, uses the locally running Ollama instance.
- **Claude API** -- enter your Anthropic API key.
- **OpenAI** -- enter your OpenAI API key.

## API Docs

FastAPI auto-generates interactive API documentation, available at:

[http://localhost:8000/docs](http://localhost:8000/docs)
