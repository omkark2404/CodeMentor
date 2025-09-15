import React, { useRef, useState } from 'react';
import { LANGUAGES } from '@/utils/constants';
import { useAnalysis } from '@/contexts/AnalysisContext';
import Editor from '@monaco-editor/react';

const CodeInput: React.FC = () => {
  const { analyzeViaSocket, loading } = useAnalysis();
  const [language, setLanguage] = useState('cpp');
  const [code, setCode] = useState<string>('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const onUpload = (file: File) => {
    const reader = new FileReader();
    reader.onload = () => setCode(String(reader.result || ''));
    reader.readAsText(file);
  };

  const handleAnalyze = () => {
    analyzeViaSocket(code, language);
  };

  return (
    <div className="rounded-lg shadow-sm border p-6 bg-white dark:bg-gray-800 dark:border-gray-700">
      <h2 className="text-lg font-semibold mb-4">Code Input</h2>
      <div className="mb-4">
        <label className="block text-sm font-medium mb-2">Language</label>
        <select
          value={language}
          onChange={(e) => setLanguage(e.target.value)}
          className="w-full px-3 py-2 border rounded-lg bg-white dark:bg-gray-700 dark:border-gray-600"
        >
          {LANGUAGES.map((l) => (
            <option key={l.id} value={l.id}>{l.name}</option>
          ))}
        </select>
      </div>

      <div className="mb-4">
        <div className="flex items-center justify-between mb-2">
          <label className="block text-sm font-medium">Code</label>
          <div className="space-x-2">
            <input ref={fileInputRef} type="file" accept=".c,.cpp,.cs,.py,.java,.js,.r,.rs,.txt" className="hidden" onChange={(e) => e.target.files && onUpload(e.target.files[0])} />
            <button onClick={() => fileInputRef.current?.click()} className="px-3 py-1 text-sm rounded border">Upload</button>
          </div>
        </div>
        <div className="h-[420px] rounded-lg overflow-hidden border dark:border-gray-700">
          <Editor
            height="420px"
            defaultLanguage="cpp"
            language={language === 'cpp' ? 'cpp' : language}
            theme={document.documentElement.classList.contains('dark') ? 'vs-dark' : 'light'}
            value={code}
            onChange={(v) => setCode(v || '')}
            options={{ fontSize: 14, minimap: { enabled: false } }}
          />
        </div>
      </div>

      <button
        onClick={handleAnalyze}
        disabled={loading || !code.trim()}
        className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-medium py-2 px-4 rounded-lg"
      >
        {loading ? 'Analyzing...' : 'Analyze Code'}
      </button>
    </div>
  );
};

export default CodeInput;
