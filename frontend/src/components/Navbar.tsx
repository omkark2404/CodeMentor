import React from 'react';
import { Link, NavLink } from 'react-router-dom';
import { useTheme } from '@/contexts/ThemeContext';
import { useAuth } from '@/contexts/AuthContext';
import { api, endpoints } from '@/services/api';

type ModelStatus = {
  model_loaded: boolean;
  device: string;
  model_path: string;
};

const Navbar: React.FC = () => {
  const { theme, toggleTheme } = useTheme();
  const { user, logout } = useAuth();
  const [model, setModel] = React.useState<ModelStatus | null>(null);
  const [msLoading, setMsLoading] = React.useState(false);

  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `px-3 py-2 rounded-md text-sm font-medium ${
      isActive ? 'text-blue-600' : theme === 'dark' ? 'text-gray-300 hover:text-white' : 'text-gray-600 hover:text-gray-900'
    }`;

  React.useEffect(() => {
    let mounted = true;
    const fetchStatus = async () => {
      try {
        setMsLoading(true);
        const res = await api.get(endpoints.modelStatus);
        if (!mounted) return;
        setModel(res.data as ModelStatus);
      } catch {
        if (!mounted) return;
        setModel({ model_loaded: false, device: 'unknown', model_path: '' });
      } finally {
        if (mounted) setMsLoading(false);
      }
    };
    fetchStatus();
    const id = setInterval(fetchStatus, 15000);
    return () => { mounted = false; clearInterval(id); };
  }, []);

  return (
    <nav className={`border-b ${theme === 'dark' ? 'bg-gray-800 border-gray-700' : 'bg-white border-gray-200'}`}>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="h-16 flex items-center justify-between">
          <Link to="/" className="text-xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">CodeMentor</Link>
          <div className="flex items-center space-x-2">
            <NavLink to="/" className={linkClass} end>Home</NavLink>
            <NavLink to="/history" className={linkClass}>History</NavLink>
            <NavLink to="/dashboard" className={linkClass}>Dashboard</NavLink>
            {/* Model status indicator */}
            <div className="flex items-center ml-2" title={model ? `Model: ${model.model_loaded ? 'Loaded' : 'Unavailable'} (${model.device})` : 'Checking model…'}>
              <span
                className={`inline-block w-2.5 h-2.5 rounded-full ${
                  msLoading ? 'bg-yellow-400 animate-pulse' : model?.model_loaded ? 'bg-green-500' : 'bg-red-500'
                }`}
                aria-label={model?.model_loaded ? 'Model loaded' : 'Model unavailable'}
              />
            </div>
            {user ? (
              <>
                <span className="text-sm px-2">{user.username}</span>
                <button onClick={logout} className="px-3 py-2 text-sm rounded-md bg-gray-100 dark:bg-gray-700">Logout</button>
              </>
            ) : (
              <NavLink to="/auth" className={linkClass}>Login</NavLink>
            )}
            <button onClick={toggleTheme} className="p-2 rounded-md" aria-label="Toggle theme">
              {theme === 'dark' ? '☀️' : '🌙'}
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
