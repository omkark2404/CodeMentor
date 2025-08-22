import React, { useState, useContext } from 'react';
import axios from 'axios';
import { AuthContext } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';

const AuthForm = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [isLogin, setIsLogin] = useState(true);
  const [loading, setLoading] = useState(false);
  const { login } = useContext(AuthContext);
  const navigate = useNavigate();

  const handleSubmit = async () => {
    if (!username || !password) return;
    setLoading(true);
    try {
      const endpoint = isLogin ? '/api/login' : '/api/register';
      const base = import.meta.env.VITE_BACKEND_URL || 'http://localhost:5000';
      const res = await axios.post(`${base}${endpoint}`, { username, password });
      if (isLogin && res.data?.token) {
        localStorage.setItem('token', res.data.token);
        login();
      }
      navigate('/');
    } catch (err) {
      alert('Authentication error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 flex items-center justify-center bg-black/60">
      <div className="bg-gray-800 p-6 rounded-lg w-full max-w-sm">
        <h2 className="text-white text-xl font-semibold mb-4">{isLogin ? 'Login' : 'Register'}</h2>
        <input value={username} onChange={e => setUsername(e.target.value)} placeholder="Username" className="block mb-3 p-2 w-full bg-gray-900 text-white rounded border border-gray-700" />
        <input type="password" value={password} onChange={e => setPassword(e.target.value)} placeholder="Password" className="block mb-4 p-2 w-full bg-gray-900 text-white rounded border border-gray-700" />
        <div className="flex items-center gap-2">
          <button onClick={handleSubmit} disabled={loading} className="p-2 bg-blue-600 hover:bg-blue-500 text-white rounded w-full">{loading ? 'Please wait...' : (isLogin ? 'Login' : 'Register')}</button>
          <button onClick={() => setIsLogin(!isLogin)} className="px-3 py-2 text-blue-300">Toggle</button>
        </div>
      </div>
    </div>
  );
};

export default AuthForm;


