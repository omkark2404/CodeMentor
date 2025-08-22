import React, { useEffect, useRef, useState } from 'react';
import VanillaTilt from 'vanilla-tilt';
import { CopyToClipboard } from 'react-copy-to-clipboard';

const ResultsDisplay = ({ analysisResults, onClear }) => {
  const [expandedSections, setExpandedSections] = useState({ bugs: true, fixes: true, suggestions: true });
  const cardRef = useRef(null);

  useEffect(() => {
    if (cardRef.current) {
      VanillaTilt.init(cardRef.current, { max: 12, speed: 400, glare: true, 'max-glare': 0.2 });
      return () => cardRef.current?.vanillaTilt?.destroy();
    }
    return undefined;
  }, []);

  if (!analysisResults) return null;

  const toggleSection = (section) => {
    setExpandedSections(prev => ({ ...prev, [section]: !prev[section] }));
  };

  const getSeverityColor = (severity) => {
    switch (severity?.toLowerCase()) {
      case 'high': return 'bg-red-500';
      case 'medium': return 'bg-yellow-500';
      case 'low': return 'bg-blue-500';
      default: return 'bg-gray-500';
    }
  };

  const getSeverityText = (severity) => {
    switch (severity?.toLowerCase()) {
      case 'high': return 'High Priority';
      case 'medium': return 'Medium Priority';
      case 'low': return 'Low Priority';
      default: return 'Info';
    }
  };

  const renderBugs = () => {
    if (!analysisResults.bugs || analysisResults.bugs.length === 0) {
      return (
        <div className="text-center py-8">
          <div className="w-16 h-16 bg-green-500 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
          </div>
          <h3 className="text-lg font-semibold text-white mb-2">No Bugs Found!</h3>
          <p className="text-gray-300">Your code looks clean and well-structured.</p>
        </div>
      );
    }
    return (
      <div className="space-y-4">
        {analysisResults.bugs.map((bug, index) => (
          <div key={index} className="bg-red-900/20 border border-red-500/30 rounded-lg p-4 hover:bg-red-900/30 transition-colors duration-200">
            <div className="flex items-start justify-between mb-3">
              <div className="flex items-center space-x-3">
                <div className={`w-3 h-3 rounded-full ${getSeverityColor(bug.severity)}`}></div>
                <span className={`px-2 py-1 rounded-full text-xs font-medium ${getSeverityColor(bug.severity)} text-white`}>{getSeverityText(bug.severity)}</span>
                {bug.line && bug.line !== 'unknown' && (<span className="text-sm text-gray-400">Line {bug.line}</span>)}
              </div>
              <span className="text-sm text-red-300 capitalize">{bug.type?.replace('_', ' ')}</span>
            </div>
            <div className="flex items-center justify-between">
              <p className="text-white font-medium mb-2">{bug.description}</p>
              <CopyToClipboard text={bug.description || ''}>
                <button className="text-blue-300 text-xs hover:text-blue-200">Copy</button>
              </CopyToClipboard>
            </div>
          </div>
        ))}
      </div>
    );
  };

  const renderFixes = () => {
    if (!analysisResults.fixes || analysisResults.fixes.length === 0) {
      return (
        <div className="text-center py-8">
          <div className="w-16 h-16 bg-blue-500 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>
          </div>
          <h3 className="text-lg font-semibold text-white mb-2">No Fixes Needed</h3>
          <p className="text-gray-300">Your code doesn't require any fixes at the moment.</p>
        </div>
      );
    }
    return (
      <div className="space-y-4">
        {analysisResults.fixes.map((fix, index) => (
          <div key={index} className="bg-blue-900/20 border border-blue-500/30 rounded-lg p-4 hover:bg-blue-900/30 transition-colors duration-200">
            <div className="flex items-start justify-between mb-3">
              <div className="flex items-center space-x-3">
                <div className="w-3 h-3 rounded-full bg-blue-500"></div>
                <span className="px-2 py-1 rounded-full text-xs font-medium bg-blue-500 text-white">Fix Available</span>
                {fix.line && fix.line !== 'unknown' && (<span className="text-sm text-gray-400">Line {fix.line}</span>)}
              </div>
              <CopyToClipboard text={`${fix.bug_description || ''} -> ${fix.fix_suggestion || ''}`}>
                <button className="text-blue-300 text-xs hover:text-blue-200">Copy</button>
              </CopyToClipboard>
            </div>
            <div className="space-y-2">
              <p className="text-white font-medium">{fix.bug_description}</p>
              <p className="text-blue-200">{fix.fix_suggestion}</p>
            </div>
          </div>
        ))}
      </div>
    );
  };

  const renderSuggestions = () => {
    if (!analysisResults.suggestions || analysisResults.suggestions.length === 0) {
      return (
        <div className="text-center py-8">
          <div className="w-16 h-16 bg-purple-500 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" /></svg>
          </div>
          <h3 className="text-lg font-semibold text-white mb-2">Perfect Code!</h3>
          <p className="text-gray-300">Your code follows all the best practices we recommend.</p>
        </div>
      );
    }
    return (
      <div className="space-y-4">
        {analysisResults.suggestions.map((suggestion, index) => (
          <div key={index} className="bg-purple-900/20 border border-purple-500/30 rounded-lg p-4 hover:bg-purple-900/30 transition-colors duration-200">
            <div className="flex items-start justify-between mb-3">
              <div className="flex items-center space-x-3">
                <div className={`w-3 h-3 rounded-full ${getSeverityColor(suggestion.severity)}`}></div>
                <span className={`px-2 py-1 rounded-full text-xs font-medium ${getSeverityColor(suggestion.severity)} text-white`}>{getSeverityText(suggestion.severity)}</span>
              </div>
              <CopyToClipboard text={suggestion.description || ''}>
                <button className="text-purple-300 text-xs hover:text-purple-200">Copy</button>
              </CopyToClipboard>
            </div>
            <div className="space-y-2">
              <p className="text-white font-medium">{suggestion.description}</p>
              {suggestion.reasoning && (<p className="text-purple-200 text-sm">{suggestion.reasoning}</p>)}
            </div>
          </div>
        ))}
      </div>
    );
  };

  const handlePrint = () => window.print();

  return (
    <div ref={cardRef} className="w-full max-w-4xl mx-auto p-6 bg-gray-800 rounded-xl shadow-2xl animate-slide-up">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-white">Analysis Results</h2>
        <div className="flex gap-2">
          <button onClick={handlePrint} className="px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-lg">Export PDF</button>
          <button onClick={onClear} className="px-4 py-2 bg-gray-600 hover:bg-gray-500 text-white rounded-lg">Clear Results</button>
        </div>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="bg-gray-700 rounded-lg p-4 text-center"><div className="text-2xl font-bold text-red-400">{analysisResults.bugs?.length || 0}</div><div className="text-sm text-gray-300">Issues Found</div></div>
        <div className="bg-gray-700 rounded-lg p-4 text-center"><div className="text-2xl font-bold text-blue-400">{analysisResults.fixes?.length || 0}</div><div className="text-sm text-gray-300">Fixes Available</div></div>
        <div className="bg-gray-700 rounded-lg p-4 text-center"><div className="text-2xl font-bold text-purple-400">{analysisResults.suggestions?.length || 0}</div><div className="text-sm text-gray-300">Suggestions</div></div>
      </div>
      <div className="space-y-6">
        <div className="bg-gray-700 rounded-lg overflow-hidden">
          <button onClick={() => toggleSection('bugs')} className="w-full px-6 py-4 bg-red-600 hover:bg-red-700 transition-colors duration-200 flex items-center justify-between">
            <div className="flex items-center space-x-3"><span className="text-white font-semibold">Bugs & Issues</span><span className="bg-red-500 text-white text-xs px-2 py-1 rounded-full">{analysisResults.bugs?.length || 0}</span></div>
            <svg className={`w-5 h-5 text-white transform transition-transform duration-200 ${expandedSections.bugs ? 'rotate-180' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" /></svg>
          </button>
          {expandedSections.bugs && (<div className="p-6">{renderBugs()}</div>)}
        </div>
        <div className="bg-gray-700 rounded-lg overflow-hidden">
          <button onClick={() => toggleSection('fixes')} className="w-full px-6 py-4 bg-blue-600 hover:bg-blue-700 transition-colors duration-200 flex items-center justify-between">
            <div className="flex items-center space-x-3"><span className="text-white font-semibold">Fixes & Solutions</span><span className="bg-blue-500 text-white text-xs px-2 py-1 rounded-full">{analysisResults.fixes?.length || 0}</span></div>
            <svg className={`w-5 h-5 text-white transform transition-transform duration-200 ${expandedSections.fixes ? 'rotate-180' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" /></svg>
          </button>
          {expandedSections.fixes && (<div className="p-6">{renderFixes()}</div>)}
        </div>
        <div className="bg-gray-700 rounded-lg overflow-hidden">
          <button onClick={() => toggleSection('suggestions')} className="w-full px-6 py-4 bg-purple-600 hover:bg-purple-700 transition-colors duration-200 flex items-center justify-between">
            <div className="flex items-center space-x-3"><span className="text-white font-semibold">Improvements & Best Practices</span><span className="bg-purple-500 text-white text-xs px-2 py-1 rounded-full">{analysisResults.suggestions?.length || 0}</span></div>
            <svg className={`w-5 h-5 text-white transform transition-transform duration-200 ${expandedSections.suggestions ? 'rotate-180' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" /></svg>
          </button>
          {expandedSections.suggestions && (<div className="p-6">{renderSuggestions()}</div>)}
        </div>
      </div>
    </div>
  );
};

export default ResultsDisplay;