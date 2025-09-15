import React, { useState } from 'react';
import type { Bug, Fix, Suggestion } from '@/types';
import { useAnalysis } from '@/contexts/AnalysisContext';

const Section: React.FC<{ title: string; count: number; children: React.ReactNode; color: string }>
  = ({ title, count, children, color }) => (
  <div>
    <h3 className={`font-medium mb-2 ${color}`}>{title} ({count})</h3>
    <div className="space-y-2">{children}</div>
  </div>
);

const Card: React.FC<{ children: React.ReactNode; className?: string }>
  = ({ children, className = '' }) => (
  <div className={`p-3 rounded border-l-4 ${className}`}>{children}</div>
);

const ResultsDisplay: React.FC = () => {
  const { results } = useAnalysis();
  const [expanded, setExpanded] = useState<Record<string, boolean>>({});

  if (!results) {
    return (
      <div className="rounded-lg shadow-sm border p-6 bg-white dark:bg-gray-800 dark:border-gray-700">
        <h2 className="text-lg font-semibold mb-4">Analysis Results</h2>
        <div className="text-center py-12 text-gray-500 dark:text-gray-400">
          <p>No analysis results yet.</p>
          <p className="text-sm mt-1">Enter some code and click "Analyze Code" to get started.</p>
        </div>
      </div>
    );
  }

  const copy = async (text: string) => {
    try { await navigator.clipboard.writeText(text); } catch {}
  };

  return (
    <div className="rounded-lg shadow-sm border p-6 bg-white dark:bg-gray-800 dark:border-gray-700">
      <h2 className="text-lg font-semibold mb-4">Analysis Results</h2>

      <div className="space-y-6">
        <Section title="Bugs" count={results.bugs.length} color="text-red-600 dark:text-red-400">
          {results.bugs.map((bug: Bug) => (
            <Card key={bug.id} className={bug.severity === 'error' ? 'border-red-500 bg-red-50 dark:bg-red-900/20' : 'border-yellow-500 bg-yellow-50 dark:bg-yellow-900/20'}>
              <div className="flex justify-between items-start">
                <div>
                  <p className="text-sm font-medium">Line {bug.line}</p>
                  <p className="text-sm">{bug.message}</p>
                </div>
                <div className="flex items-center space-x-2">
                  <span className="px-2 py-1 text-xs rounded bg-gray-100 dark:bg-gray-700">{bug.severity}</span>
                  <button className="text-xs underline" onClick={() => setExpanded((e) => ({ ...e, [bug.id]: !e[bug.id] }))}>
                    {expanded[bug.id] ? 'Hide' : 'Details'}
                  </button>
                </div>
              </div>
              {expanded[bug.id] && (
                <div className="mt-2 text-xs text-gray-600 dark:text-gray-400">Type: {bug.type}</div>
              )}
            </Card>
          ))}
        </Section>

        <Section title="Suggested Fixes" count={results.fixes.length} color="text-blue-600 dark:text-blue-400">
          {results.fixes.map((fix: Fix) => (
            <Card key={fix.id} className="border-blue-500 bg-blue-50 dark:bg-blue-900/20">
              <p className="text-sm font-medium">Line {fix.line}</p>
              <p className="text-sm">{fix.message}</p>
              <div className="flex items-center justify-between mt-1">
                <p className="text-sm text-gray-600 dark:text-gray-400">{fix.suggestion}</p>
                <button onClick={() => copy(fix.suggestion)} className="text-xs underline">Copy</button>
              </div>
            </Card>
          ))}
        </Section>

        <Section title="Suggestions" count={results.suggestions.length} color="text-green-600 dark:text-green-400">
          {results.suggestions.map((s: Suggestion) => (
            <Card key={s.id} className="border-green-500 bg-green-50 dark:bg-green-900/20">
              <p className="text-sm font-medium">{s.message}</p>
              <div className="flex items-center justify-between mt-1">
                <p className="text-sm text-gray-600 dark:text-gray-400">{s.improvement}</p>
                <button onClick={() => copy(`${s.message}\n${s.improvement}`)} className="text-xs underline">Copy</button>
              </div>
            </Card>
          ))}
        </Section>
      </div>
    </div>
  );
};

export default ResultsDisplay;
