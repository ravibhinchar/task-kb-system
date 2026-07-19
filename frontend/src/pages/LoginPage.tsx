import { useState, type FormEvent } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function LoginPage() {
  const { login, isLoading, error, user } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('admin@example.com');
  const [password, setPassword] = useState('Admin@123');

  if (user) return <Navigate to="/documents" replace />;

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    try {
      await login(email, password);
      navigate('/documents');
    } catch {
      // error already surfaced via useAuth().error
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center px-4">
      <div className="card w-full max-w-sm p-6">
        <h1 className="text-lg font-semibold mb-1">AI Task & Knowledge Hub</h1>
        <p className="text-sm text-[var(--color-slate)] mb-5">Sign in to continue.</p>

        <form onSubmit={onSubmit} className="space-y-3">
          <div>
            <label className="block text-xs font-medium mb-1">Email</label>
            <input className="input w-full" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Password</label>
            <input className="input w-full" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          </div>
          {error && <p className="text-sm text-[var(--color-danger)]">{error}</p>}
          <button type="submit" disabled={isLoading} className="btn-primary w-full py-2 text-sm">
            {isLoading ? 'Signing in…' : 'Sign in'}
          </button>
        </form>

        <div className="mt-5 pt-4 border-t border-[var(--color-line)] text-xs text-[var(--color-slate)] space-y-1">
          <p className="font-medium text-[var(--color-ink)]">Seeded demo accounts:</p>
          <p>Admin — admin@example.com / Admin@123</p>
          <p>User — user@example.com / User@123</p>
        </div>
      </div>
    </div>
  );
}
