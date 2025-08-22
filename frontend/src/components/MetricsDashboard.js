import React, { useEffect, useState } from 'react';
import { Bar } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend } from 'chart.js';
import axios from 'axios';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

const MetricsDashboard = () => {
  const [metrics, setMetrics] = useState({ precision: 0, recall: 0, f1: 0 });

  useEffect(() => {
    const base = import.meta.env.VITE_BACKEND_URL || 'http://localhost:5000';
    axios.get(`${base}/api/metrics`).then(res => setMetrics(res.data)).catch(() => {});
  }, []);

  const data = {
    labels: ['Precision', 'Recall', 'F1'],
    datasets: [
      { label: 'Metrics', data: [metrics.precision, metrics.recall, metrics.f1], backgroundColor: 'rgba(75,192,192,0.6)' }
    ],
  };

  return (
    <div className="pt-20 p-4 max-w-3xl mx-auto">
      <div className="p-4 bg-gray-800 rounded">
        <Bar data={data} />
      </div>
    </div>
  );
};

export default MetricsDashboard;


