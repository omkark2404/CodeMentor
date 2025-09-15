import React, { useEffect, useRef } from 'react';
import { api, endpoints } from '@/services/api';
import { Chart, ArcElement, BarElement, CategoryScale, LinearScale, Legend, Tooltip } from 'chart.js';
import { useTheme } from '@/contexts/ThemeContext';

Chart.register(ArcElement, BarElement, CategoryScale, LinearScale, Legend, Tooltip);

const MetricsDashboard: React.FC = () => {
  const { theme } = useTheme();
  const precisionRef = useRef<HTMLCanvasElement | null>(null);
  const usageRef = useRef<HTMLCanvasElement | null>(null);
  const charts = useRef<{ precision?: Chart; usage?: Chart }>({});

  useEffect(() => {
    let isMounted = true;

    const load = async () => {
      try {
        const res = await api.get(endpoints.metrics);
        if (!isMounted) return;
        const data = res.data || { precision: 0.83, recall: 0.79, f1: 0.81, usage: [12, 22, 30, 18, 27, 33, 40] };

        if (precisionRef.current) {
          charts.current.precision?.destroy();
          charts.current.precision = new Chart(precisionRef.current, {
            type: 'bar',
            data: {
              labels: ['Precision', 'Recall', 'F1'],
              datasets: [
                {
                  label: 'Scores',
                  data: [data.precision, data.recall, data.f1],
                  backgroundColor: ['#22c55e', '#3b82f6', '#a855f7']
                }
              ]
            },
            options: {
              responsive: true,
              plugins: { legend: { display: false } },
              scales: {
                y: { beginAtZero: true, max: 1 }
              }
            }
          });
        }

        if (usageRef.current) {
          charts.current.usage?.destroy();
          charts.current.usage = new Chart(usageRef.current, {
            type: 'bar',
            data: {
              labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
              datasets: [
                {
                  label: 'Analyses',
                  data: data.usage,
                  backgroundColor: theme === 'dark' ? '#60a5fa' : '#2563eb'
                }
              ]
            },
            options: {
              responsive: true,
              scales: { y: { beginAtZero: true } }
            }
          });
        }
      } catch {
        // ignore for dashboard mock
      }
    };

    load();
    return () => {
      isMounted = false;
      charts.current.precision?.destroy();
      charts.current.usage?.destroy();
    };
  }, [theme]);

  return (
    <div className="max-w-5xl mx-auto p-6">
      <h2 className="text-lg font-semibold mb-4">Dashboard</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="rounded-lg shadow-sm border p-4 bg-white dark:bg-gray-800 dark:border-gray-700">
          <h3 className="font-medium mb-2">Model Metrics</h3>
          <canvas ref={precisionRef} height={200} />
        </div>
        <div className="rounded-lg shadow-sm border p-4 bg-white dark:bg-gray-800 dark:border-gray-700">
          <h3 className="font-medium mb-2">Weekly Usage</h3>
          <canvas ref={usageRef} height={200} />
        </div>
      </div>
    </div>
  );
};

export default MetricsDashboard;
