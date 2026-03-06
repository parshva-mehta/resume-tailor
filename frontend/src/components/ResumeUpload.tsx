import { useRef, useState } from 'react';

interface Props {
  onUpload: (file: File) => void;
  uploaded: File | null;
}

export default function ResumeUpload({ onUpload, uploaded }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);

  function handleFiles(files: FileList | null) {
    if (!files || files.length === 0) return;
    const file = files[0];
    if (file.type !== 'application/pdf' && !file.name.endsWith('.pdf')) {
      alert('Please upload a PDF file.');
      return;
    }
    onUpload(file);
  }

  return (
    <div
      className={`upload-zone ${dragging ? 'dragging' : ''} ${uploaded ? 'uploaded' : ''}`}
      onClick={() => inputRef.current?.click()}
      onDragOver={e => { e.preventDefault(); setDragging(true); }}
      onDragLeave={() => setDragging(false)}
      onDrop={e => { e.preventDefault(); setDragging(false); handleFiles(e.dataTransfer.files); }}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".pdf"
        style={{ display: 'none' }}
        onChange={e => handleFiles(e.target.files)}
      />
      {uploaded ? (
        <div className="upload-success">
          <span className="upload-check">✓</span>
          <span className="upload-filename">{uploaded.name}</span>
          <span className="upload-change">Click to change</span>
        </div>
      ) : (
        <div className="upload-prompt">
          <div className="upload-icon">📄</div>
          <p className="upload-text">Drag & drop your resume here</p>
          <p className="upload-sub">or click to browse — PDF only</p>
        </div>
      )}
    </div>
  );
}
