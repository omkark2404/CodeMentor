import React, { useState } from 'react';
import { useAuth } from '@/contexts/AuthContext';

const AuthForm: React.FC = () => {
  const { login, register, loading } = useAuth();
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    try {
      if (mode === 'login') {
        await login(username.trim(), password);
        setSuccess('Logged in successfully');
      } else {
        await register(username.trim(), password);
        setSuccess('Registered and logged in successfully');
      }
    } catch (err: any) {
      setError(err?.response?.data?.error || 'Authentication failed');
    }
  };

  return (
    <div className="max-w-md mx-auto mt-10 rounded-lg shadow-sm border p-6 bg-white dark:bg-gray-800 dark:border-gray-700">
      <h2 className="text-lg font-semibold mb-4">{mode === 'login' ? 'Login' : 'Register'}</h2>
      <form onSubmit={onSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium mb-1">Username</label>
          <input
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            className="w-full px-3 py-2 border rounded-lg bg-white dark:bg-gray-700 dark:border-gray-600"
            required
            minLength={3}
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Password</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full px-3 py-2 border rounded-lg bg-white dark:bg-gray-700 dark:border-gray-600"
            required
            minLength={6}
          />
        </div>
        {error && <p className="text-sm text-red-600">{error}</p>}
        {success && <p className="text-sm text-green-600">{success}</p>}
        <button
          type="submit"
          disabled={loading}
          className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-medium py-2 px-4 rounded-lg"
        >
          {loading ? 'Please wait...' : mode === 'login' ? 'Login' : 'Register'}
        </button>
      </form>
      <div className="text-sm text-center mt-4">
        {mode === 'login' ? (
          <button className="underline" onClick={() => setMode('register')}>Create an account</button>
        ) : (
          <button className="underline" onClick={() => setMode('login')}>Have an account? Login</button>
        )}
      </div>
    </div>
  );
};

export default AuthForm;
