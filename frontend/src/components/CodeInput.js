import React, { useEffect, useRef, useState } from 'react';
import Prism from 'prismjs';
import 'prismjs/themes/prism-okaidia.css';
import io from 'socket.io-client';

const languages = ['c', 'cpp', 'csharp', 'python', 'java', 'javascript', 'r', 'rust'];

const CodeInput = ({ onAnalysisComplete, onError }) => {
  const [code, setCode] = useState('');
  const [loading, setLoading] = useState(false);
  const [language, setLanguage] = useState('python');
  const [progress, setProgress] = useState('');
  const socket = useRef(null);
  const textareaRef = useRef(null);

  useEffect(() => {
    const base = import.meta.env.VITE_BACKEND_URL || 'http://localhost:5000';
    socket.current = io(`${base}/ws/analyze`);
    socket.current.on('connect', () => setProgress('Connected.'));
    socket.current.on('progress', (data) => setProgress(data.status));
    socket.current.on('results', (results) => {
      setLoading(false);
      onAnalysisComplete(results);
    });
    return () => socket.current?.disconnect();
  }, [onAnalysisComplete]);

  useEffect(() => {
    if (textareaRef.current) {
      Prism.highlightElement(textareaRef.current);
    }
  }, [code, language]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!code.trim()) {
      onError('Please enter some code to analyze');
      return;
    }
    setLoading(true);
    setProgress('Submitting...');
    socket.current.emit('analyze', { code, language });
  };

  const handleClear = () => {
    setCode('');
    onAnalysisComplete(null);
  };

  const handleSampleCode = () => {
    const sampleCode = `def fibonacci(n):\n    if n <= 1:\n        return n\n    return fibonacci(n-1) + fibonacci(n-2)\n\nresult = fibonacci(10)`;
    setCode(sampleCode);
    onAnalysisComplete(null);
  };

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (evt) => setCode(String(evt.target.result || ''));
    reader.readAsText(file);
  };

  return (
    <div className="w-full max-w-4xl mx-auto p-6 bg-gray-800 rounded-xl shadow-2xl animate-fade-in">
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-white mb-2">Analyze Your Code</h2>
        <p className="text-gray-300">Paste your code below and get real-time analysis</p>
      </div>
      <div className="mb-4">
        <label htmlFor="language" className="block text-sm font-medium text-gray-300 mb-2">Programming Language</label>
        <select id="language" value={language} onChange={(e) => setLanguage(e.target.value)} className="bg-gray-700 border border-gray-600 text-white text-sm rounded-lg focus:ring-blue-500 focus:border-blue-500 block w-full p-2.5">
          {languages.map((lang) => <option key={lang} value={lang}>{lang.toUpperCase()}</option>)}
        </select>
      </div>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="code" className="block text-sm font-medium text-gray-300 mb-2">Code Snippet</label>
          <textarea ref={textareaRef} id="code" value={code} onChange={(e) => setCode(e.target.value)} placeholder="Paste your code here..." className={`language-${language} code-editor w-full h-64 p-4 text-sm bg-gray-900 border border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-white resize-none`} disabled={loading} />
        </div>
        <input type="file" onChange={handleFileUpload} className="text-sm text-gray-300" />
        <div className="flex flex-wrap gap-3">
          <button type="submit" disabled={loading || !code.trim()} className="flex-1 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 disabled:opacity-50 disabled:cursor-not-allowed text-white font-bold py-3 px-6 rounded-lg transition-all duration-200">
            {loading ? 'Analyzing...' : 'Analyze Code'}
          </button>
          <button type="button" onClick={handleSampleCode} disabled={loading} className="px-6 py-3 bg-gray-600 hover:bg-gray-500 disabled:opacity-50 text-white font-medium rounded-lg">Load Sample</button>
          <button type="button" onClick={handleClear} disabled={loading} className="px-6 py-3 bg-red-600 hover:bg-red-500 disabled:opacity-50 text-white font-medium rounded-lg">Clear</button>
        </div>
      </form>
      {loading && <div className="mt-3 text-green-400 text-sm">{progress}</div>}
    </div>
  );
};

export default CodeInput;