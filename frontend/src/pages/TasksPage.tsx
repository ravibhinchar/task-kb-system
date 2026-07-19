import { useEffect, useState, type FormEvent } from 'react';
import { apiClient } from '../api/client';
import { useAuth } from '../context/AuthContext';
import type { Task, TaskStatus, UserOut } from '../types';

export default function TasksPage() {
  const { user } = useAuth();
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [statusFilter, setStatusFilter] = useState<'all' | TaskStatus>('all');

  const [users, setUsers] = useState<UserOut[]>([]);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [assignedTo, setAssignedTo] = useState<number | ''>('');
  const [creating, setCreating] = useState(false);
  const [createError, setCreateError] = useState<string | null>(null);

  const loadTasks = () => {
    setLoading(true);
    setError(null);
    const params: Record<string, string> = {};
    if (statusFilter !== 'all') params.status = statusFilter;
    apiClient
      .get<Task[]>('/tasks', { params })
      .then((res) => setTasks(res.data))
      .catch(() => setError('Could not load tasks.'))
      .finally(() => setLoading(false));
  };

  useEffect(loadTasks, [statusFilter]);

  useEffect(() => {
    if (user?.role === 'admin') {
      apiClient.get<UserOut[]>('/auth/users').then((res) => {
        setUsers(res.data);
        const firstNonAdmin = res.data.find((u) => u.role === 'user');
        if (firstNonAdmin) setAssignedTo(firstNonAdmin.id);
      }).catch(() => {});
    }
  }, [user]);

  const onCreate = async (e: FormEvent) => {
    e.preventDefault();
    if (!title.trim() || assignedTo === '') return;
    setCreating(true);
    setCreateError(null);
    try {
      await apiClient.post('/tasks', { title, description, assigned_to: assignedTo });
      setTitle('');
      setDescription('');
      loadTasks();
    } catch (err: any) {
      setCreateError(err?.response?.data?.detail || 'Could not create task.');
    } finally {
      setCreating(false);
    }
  };

  const markCompleted = async (task: Task) => {
    const nextStatus: TaskStatus = task.status === 'pending' ? 'completed' : 'pending';
    try {
      await apiClient.patch(`/tasks/${task.id}/status`, { status: nextStatus });
      loadTasks();
    } catch {
      setError('Could not update task status.');
    }
  };

  return (
    <div className="space-y-8">
      {user?.role === 'admin' && (
        <div>
          <h2 className="text-base font-semibold mb-2">Create & Assign Task</h2>
          <form onSubmit={onCreate} className="card p-4 space-y-3">
            <div className="grid sm:grid-cols-2 gap-3">
              <input className="input" placeholder="Task title" value={title} onChange={(e) => setTitle(e.target.value)} required />
              <select className="input" value={assignedTo} onChange={(e) => setAssignedTo(Number(e.target.value))} required>
                <option value="" disabled>Assign to…</option>
                {users.map((u) => (
                  <option key={u.id} value={u.id}>{u.name} ({u.role})</option>
                ))}
              </select>
            </div>
            <textarea className="input w-full" placeholder="Description (optional)" value={description} onChange={(e) => setDescription(e.target.value)} rows={2} />
            {createError && <p className="text-sm text-[var(--color-danger)]">{createError}</p>}
            <button type="submit" disabled={creating} className="btn-primary px-4 py-2 text-sm">
              {creating ? 'Creating…' : 'Create Task'}
            </button>
          </form>
        </div>
      )}

      <div>
        <div className="flex items-center justify-between mb-2">
          <h2 className="text-base font-semibold">{user?.role === 'admin' ? 'All Tasks' : 'My Tasks'}</h2>
          <select className="input text-sm" value={statusFilter} onChange={(e) => setStatusFilter(e.target.value as any)}>
            <option value="all">All statuses</option>
            <option value="pending">Pending</option>
            <option value="completed">Completed</option>
          </select>
        </div>

        {loading && <p className="text-sm text-[var(--color-slate)]">Loading…</p>}
        {error && <p className="text-sm text-[var(--color-danger)]">{error}</p>}
        {!loading && !error && tasks.length === 0 && (
          <p className="text-sm text-[var(--color-slate)]">No tasks match this filter.</p>
        )}
        {!loading && tasks.length > 0 && (
          <div className="card divide-y divide-[var(--color-line)]">
            {tasks.map((t) => (
              <div key={t.id} className="flex items-center justify-between px-4 py-3 gap-3">
                <div className="min-w-0">
                  <p className="text-sm font-medium truncate">{t.title}</p>
                  {t.description && <p className="text-xs text-[var(--color-slate)] truncate">{t.description}</p>}
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <span className={`badge ${t.status === 'completed' ? 'bg-green-50 text-[var(--color-success)]' : 'bg-amber-50 text-[var(--color-warn)]'}`}>
                    {t.status}
                  </span>
                  <button
                    onClick={() => markCompleted(t)}
                    className="text-xs px-2.5 py-1.5 rounded-md border border-[var(--color-line)] hover:border-[var(--color-primary)] hover:text-[var(--color-primary)]"
                  >
                    Mark {t.status === 'pending' ? 'Completed' : 'Pending'}
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
