import { useEffect, useState, type FormEvent } from 'react';
import { apiClient } from '../api/client';
import { useAuth } from '../context/AuthContext';
import type { Document, SearchResultItem } from '../types';

export default function DocumentsPage() {
  const { user } = useAuth();
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loadingDocs, setLoadingDocs] = useState(true);
  const [docsError, setDocsError] = useState<string | null>(null);

  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [uploadSuccess, setUploadSuccess] = useState<string | null>(null);

  const [query, setQuery] = useState('');
  const [searching, setSearching] = useState(false);
  const [results, setResults] = useState<SearchResultItem[] | null>(null);
  const [searchError, setSearchError] = useState<string | null>(null);

  const loadDocuments = () => {
    setLoadingDocs(true);
    setDocsError(null);
    apiClient
      .get<Document[]>('/documents')
      .then((res) => setDocuments(res.data))
      .catch(() => setDocsError('Could not load documents.'))
      .finally(() => setLoadingDocs(false));
  };

  useEffect(loadDocuments, []);

  const onUpload = async (e: FormEvent) => {
    e.preventDefault();
    if (!file) return;
    setUploading(true);
    setUploadError(null);
    setUploadSuccess(null);
    const form = new FormData();
    form.append('file', file);
    try {
      await apiClient.post('/documents', form, { headers: { 'Content-Type': 'multipart/form-data' } });
      setUploadSuccess(`Uploaded "${file.name}" and indexed for search.`);
      setFile(null);
      loadDocuments();
    } catch (err: any) {
      setUploadError(err?.response?.data?.detail || 'Upload failed.');
    } finally {
      setUploading(false);
    }
  };

  const onSearch = async (e: FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setSearching(true);
    setSearchError(null);
    try {
      const { data } = await apiClient.get('/search', { params: { q: query, top_k: 5 } });
      setResults(data.results);
    } catch {
      setSearchError('Search failed. Try again.');
    } finally {
      setSearching(false);
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-xl font-semibold mb-1">Knowledge Base Search</h1>
        <p className="text-sm text-[var(--color-slate)] mb-4">Semantic search over every uploaded document — ask in plain language.</p>
        <form onSubmit={onSearch} className="flex gap-2">
          <input
            className="input flex-1"
            placeholder="e.g. how many paid leaves do employees get?"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <button type="submit" disabled={searching} className="btn-primary px-4 py-2 text-sm whitespace-nowrap">
            {searching ? 'Searching…' : 'Search'}
          </button>
        </form>
        {searchError && <p className="text-sm text-[var(--color-danger)] mt-2">{searchError}</p>}

        {results !== null && (
          <div className="mt-4 space-y-2">
            {results.length === 0 && (
              <p className="text-sm text-[var(--color-slate)]">No matching results. Try a different phrasing, or upload more documents.</p>
            )}
            {results.map((r, i) => (
              <div key={i} className="card p-3">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-sm font-medium">{r.filename}</span>
                  <span className="badge bg-blue-50 text-[var(--color-primary)]">score {r.score.toFixed(3)}</span>
                </div>
                <p className="text-sm text-[var(--color-slate)]">{r.chunk_text}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      {user?.role === 'admin' && (
        <div>
          <h2 className="text-base font-semibold mb-2">Upload to Knowledge Base</h2>
          <form onSubmit={onUpload} className="flex items-center gap-2">
            <input
              type="file"
              accept=".pdf,.txt"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="text-sm"
            />
            <button type="submit" disabled={!file || uploading} className="btn-primary px-4 py-2 text-sm whitespace-nowrap">
              {uploading ? 'Uploading…' : 'Upload'}
            </button>
          </form>
          {uploadError && <p className="text-sm text-[var(--color-danger)] mt-2">{uploadError}</p>}
          {uploadSuccess && <p className="text-sm text-[var(--color-success)] mt-2">{uploadSuccess}</p>}
        </div>
      )}

      <div>
        <h2 className="text-base font-semibold mb-2">All Documents</h2>
        {loadingDocs && <p className="text-sm text-[var(--color-slate)]">Loading…</p>}
        {docsError && <p className="text-sm text-[var(--color-danger)]">{docsError}</p>}
        {!loadingDocs && !docsError && documents.length === 0 && (
          <p className="text-sm text-[var(--color-slate)]">No documents uploaded yet.</p>
        )}
        {!loadingDocs && documents.length > 0 && (
          <div className="card divide-y divide-[var(--color-line)]">
            {documents.map((d) => (
              <div key={d.id} className="flex items-center justify-between px-4 py-3">
                <div>
                  <p className="text-sm font-medium">{d.filename}</p>
                  <p className="text-xs text-[var(--color-slate)]">
                    {d.chunk_count} chunks · uploaded {new Date(d.uploaded_at).toLocaleDateString()}
                  </p>
                </div>
                <span className="badge bg-gray-100 text-gray-700">{d.file_type.toUpperCase()}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
