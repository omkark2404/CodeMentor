import React, { useEffect, useState } from 'react';
import { api, endpoints } from '@/services/api';

interface HistoryItem {
  id: number;
  language: string;
  code: string;
  created_at: string;
  bugs: number;
  fixes: number;
  suggestions: number;
}

interface Paginated<T> {
  items: T[];
  page: number;
  total_pages: number;
}

const HistoryView: React.FC = () => {
  const [data, setData] = useState<Paginated<HistoryItem> | null>(null);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);

  const load = async (p: number) => {
    setLoading(true);
    try {
      const res = await api.get(endpoints.history, { params: { page: p, limit: 10 } });
      setData(res.data as Paginated<HistoryItem>);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(page); }, [page]);

  return (
    <div className="max-w-5xl mx-auto p-6">
      <h2 className="text-lg font-semibold mb-4">History</h2>
      <div className="rounded-lg shadow-sm border bg-white dark:bg-gray-800 dark:border-gray-700">
        {loading ? (
          <div className="p-6">Loading...</div>
        ) : data && data.items.length ? (
          <ul className="divide-y divide-gray-200 dark:divide-gray-700">
            {data.items.map((item) => (
              <li key={item.id} className="p-4">
                <div className="flex justify-between">
                  <div>
                    <div className="text-sm text-gray-500">{new Date(item.created_at).toLocaleString()}</div>
                    <div className="font-mono text-xs mt-1 line-clamp-2 whitespace-pre-wrap">{item.code}</div>
                  </div>
                  <div className="text-sm text-right">
                    <div><span className="text-red-600">Bugs:</span> {item.bugs}</div>
                    <div><span className="text-blue-600">Fixes:</span> {item.fixes}</div>
                    <div><span className="text-green-600">Suggestions:</span> {item.suggestions}</div>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        ) : (
          <div className="p-6 text-gray-500 dark:text-gray-400">No history yet.</div>
        )}
        {data && data.total_pages > 1 && (
          <div className="flex justify-between p-4">
            <button disabled={page <= 1} onClick={() => setPage((p) => p - 1)} className="px-3 py-1 rounded border disabled:opacity-50">Prev</button>
            <div className="text-sm">Page {data.page} of {data.total_pages}</div>
            <button disabled={page >= data.total_pages} onClick={() => setPage((p) => p + 1)} className="px-3 py-1 rounded border disabled:opacity-50">Next</button>
          </div>
        )}
      </div>
    </div>
  );
};

export default HistoryView;
