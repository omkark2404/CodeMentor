import React, { useContext, useState } from 'react';
import { Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import CodeInput from './components/CodeInput';
import ResultsDisplay from './components/ResultsDisplay';
import AuthForm from './components/AuthForm';
import HistoryView from './components/HistoryView';
import MetricsDashboard from './components/MetricsDashboard';
import { AuthContext } from './contexts/AuthContext';
import './App.css';

function App() {
  const [analysisResults, setAnalysisResults] = useState(null);
  const [error, setError] = useState(null);
  const { user } = useContext(AuthContext);

  const handleAnalysisComplete = (results) => {
    setAnalysisResults(results);
    setError(null);
  };

  const handleError = (msg) => {
    setError(msg);
    setAnalysisResults(null);
  };

  const handleClearResults = () => {
    setAnalysisResults(null);
    setError(null);
  };

  const Home = user ? (
    <>
      {error && (
        <div className="max-w-4xl mx-auto mb-6 p-4 bg-red-900/20 border border-red-500/30 rounded-lg">
          <div className="flex items-center space-x-3">
            <span className="text-red-300 font-medium">{error}</span>
          </div>
        </div>
      )}
      <div className="mb-8">
        <CodeInput onAnalysisComplete={handleAnalysisComplete} onError={handleError} />
      </div>
      {analysisResults && (
        <div className="mb-8">
          <ResultsDisplay analysisResults={analysisResults} onClear={handleClearResults} />
        </div>
      )}
    </>
  ) : (
    <AuthForm />
  );

  return (
    <div className="min-h-screen bg-gray-900">
      <Navbar />
      <main className="pt-20 pb-8 px-4">
        <div className="max-w-7xl mx-auto">
          <Routes>
            <Route path="/" element={Home} />
            <Route path="/history" element={<HistoryView />} />
            <Route path="/dashboard" element={<MetricsDashboard />} />
            <Route path="/login" element={<AuthForm />} />
          </Routes>
        </div>
      </main>
    </div>
  );
}

export default App;