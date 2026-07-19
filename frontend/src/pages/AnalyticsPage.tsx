import { useEffect, useState } from 'react';
import { apiClient } from '../api/client';
import type { AnalyticsResponse } from '../types';

function StatCard({ label, value }: { label: string; value: number | string }) {
  return (
    <div className="card p-4">
      <p className="text-xs text-[var(--color-slate)] mb-1">{label}</p>
      <p className="text-2xl font-semibold">{value}</p>
    </div>
  );
}

export default function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiClient.get<AnalyticsResponse>('/analytics')
      .then((res) => setData(res.data))
      .catch(() => setError('Could not load analytics.'));
  }, []);

  if (error) return <p className="text-sm text-[var(--color-danger)]">{error}</p>;
  if (!data) return <p className="text-sm text-[var(--color-slate)]">Loading…</p>;

  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">Analytics</h1>
      <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
        <StatCard label="Total Tasks" value={data.total_tasks} />
        <StatCard label="Completed" value={data.completed_tasks} />
        <StatCard label="Pending" value={data.pending_tasks} />
        <StatCard label="Documents" value={data.total_documents} />
        <StatCard label="Total Searches" value={data.total_searches} />
      </div>

      <div>
        <h2 className="text-base font-semibold mb-2">Most Searched Queries</h2>
        {data.most_searched_queries.length === 0 && (
          <p className="text-sm text-[var(--color-slate)]">No searches yet.</p>
        )}
        {data.most_searched_queries.length > 0 && (
          <div className="card divide-y divide-[var(--color-line)]">
            {data.most_searched_queries.map((q, i) => (
              <div key={i} className="flex items-center justify-between px-4 py-2.5">
                <span className="text-sm">{q.query_text}</span>
                <span className="badge bg-blue-50 text-[var(--color-primary)]">{q.count}×</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
