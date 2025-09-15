import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider } from '@/contexts/ThemeContext';
import { AuthProvider, useAuth } from '@/contexts/AuthContext';
import { AnalysisProvider } from '@/contexts/AnalysisContext';
import Navbar from '@/components/Navbar';
import CodeInput from '@/components/CodeInput';
import ResultsDisplay from '@/components/ResultsDisplay';
import AuthForm from '@/components/AuthForm';
import HistoryView from '@/components/HistoryView';

const Dashboard = React.lazy(() => import('@/components/MetricsDashboard'));

const Protected: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { token, loading } = useAuth();
  if (loading) return <div className="p-6">Loading...</div>;
  if (!token) return <Navigate to="/auth" replace />;
  return <>{children}</>;
};

const HomePage: React.FC = () => (
  <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <CodeInput />
      <ResultsDisplay />
    </div>
  </main>
);

function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <AnalysisProvider>
          <BrowserRouter>
            <Navbar />
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/auth" element={<AuthForm />} />
              <Route path="/history" element={<Protected><HistoryView /></Protected>} />
              <Route path="/dashboard" element={<Protected><React.Suspense fallback={<div className='p-6'>Loading...</div>}><Dashboard /></React.Suspense></Protected>} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </BrowserRouter>
        </AnalysisProvider>
      </AuthProvider>
    </ThemeProvider>
  );
}

export default App;
