import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export function AppLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const navItems = [
    { to: '/documents', label: 'Documents' },
    { to: '/tasks', label: 'Tasks' },
    ...(user?.role === 'admin' ? [{ to: '/analytics', label: 'Analytics' }] : []),
  ];

  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-white border-b border-[var(--color-line)]">
        <div className="max-w-5xl mx-auto px-4 h-14 flex items-center justify-between">
          <span className="font-semibold text-sm">AI Task & Knowledge Hub</span>
          <nav className="flex items-center gap-1">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `text-sm px-3 py-1.5 rounded-md ${isActive ? 'bg-blue-50 text-[var(--color-primary)] font-medium' : 'text-[var(--color-slate)] hover:text-[var(--color-ink)]'}`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
          <div className="flex items-center gap-3 text-sm">
            <span className="text-[var(--color-slate)]">
              {user?.name} <span className="badge bg-gray-100 text-gray-700 ml-1">{user?.role}</span>
            </span>
            <button
              onClick={() => { logout(); navigate('/login'); }}
              className="text-[var(--color-slate)] hover:text-[var(--color-danger)]"
            >
              Logout
            </button>
          </div>
        </div>
      </header>
      <main className="flex-1 max-w-5xl w-full mx-auto px-4 py-6">
        <Outlet />
      </main>
    </div>
  );
}
