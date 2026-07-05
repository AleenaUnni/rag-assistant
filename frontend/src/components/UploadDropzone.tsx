import { useState, useRef, type ChangeEvent } from 'react';
import { documentsApi } from '../api/documents';

interface Props {
  workspaceId: string;
  onUploaded: () => void;
}

export function UploadDropzone({ workspaceId, onUploaded }: Props) {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFile = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setError('');
    try {
      await documentsApi.upload(workspaceId, file);
      onUploaded();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Upload failed');
    } finally {
      setUploading(false);
      if (inputRef.current) inputRef.current.value = '';
    }
  };

  return (
    <div className="upload-dropzone">
      <label className="upload-label">
        {uploading ? 'Uploading...' : 'Click to upload a document'}
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.docx,.doc,.txt,.md"
          onChange={handleFile}
          disabled={uploading}
          hidden
        />
      </label>
      {error && <div className="error">{error}</div>}
    </div>
  );
}
