import React, { useEffect, useState } from 'react';
import axios from 'axios';

const HistoryView = () => {
  const [history, setHistory] = useState([]);

  useEffect(() => {
    const token = localStorage.getItem('token');
    const base = import.meta.env.VITE_BACKEND_URL || 'http://localhost:5000';
    axios.get(`${base}/api/history`, { headers: { Authorization: token } })
      .then(res => setHistory(res.data.history || []))
      .catch(() => setHistory([]));
  }, []);

  return (
    <div className="pt-20 p-4 max-w-6xl mx-auto">
      <h2 className="text-white text-2xl font-semibold mb-4">Analysis History</h2>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {history.map(item => (
          <div key={item.id} className="bg-gray-800 p-4 rounded hover:-translate-y-1 transition">
            <div className="text-xs text-gray-400 mb-2">{item.language?.toUpperCase()}</div>
            <pre className="text-sm whitespace-pre-wrap break-words">{(item.code || '').slice(0, 200)}{(item.code || '').length > 200 ? '...' : ''}</pre>
          </div>
        ))}
      </div>
    </div>
  );
};

export default HistoryView;


