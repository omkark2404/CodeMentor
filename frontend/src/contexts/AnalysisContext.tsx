import React, { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { io, Socket } from 'socket.io-client';
import { BACKEND_URL } from '@/utils/constants';
import type { AnalysisResults } from '@/types';
import { api, endpoints } from '@/services/api';

export type Progress = { status: string };

type AnalysisContextType = {
  results: AnalysisResults | null;
  setResults: React.Dispatch<React.SetStateAction<AnalysisResults | null>>;
  progress: Progress | null;
  loading: boolean;
  analyzeViaSocket: (code: string, language: string) => void;
  reset: () => void;
};

const AnalysisContext = createContext<AnalysisContextType | undefined>(undefined);

export const AnalysisProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [results, setResults] = useState<AnalysisResults | null>(null);
  const [progress, setProgress] = useState<Progress | null>(null);
  const [loading, setLoading] = useState(false);
  const socketRef = useRef<Socket | null>(null);

  useEffect(() => {
    const s = io(`${BACKEND_URL}/ws/analyze`, { transports: ['websocket'] });
    socketRef.current = s;

    s.on('progress', (p: Progress) => setProgress(p));
    s.on('results', (r: AnalysisResults) => {
      setResults(r);
      setLoading(false);
      setProgress(null);
    });

    return () => {
      s.disconnect();
      socketRef.current = null;
    };
  }, []);

  const analyzeViaSocket = useCallback((code: string, language: string) => {
    if (!code.trim()) return;
    setLoading(true);
    setProgress({ status: 'Submitting code...' });

    const socket = socketRef.current;
    let fellBack = false;

    // Fallback timer: if no progress from socket in 1500ms, call REST
    const timer = setTimeout(async () => {
      if (!fellBack) {
        fellBack = true;
        setProgress({ status: 'WebSocket slow/unavailable, using REST…' });
        try {
          const res = await api.post(endpoints.analyze, { code, language });
          setResults(res.data as AnalysisResults);
        } catch (e) {
          setProgress({ status: 'Analysis failed via REST.' });
        } finally {
          setLoading(false);
        }
      }
    }, 1500);

    if (socket && socket.connected) {
      socket.emit('analyze', { code, language });
    } else {
      // No socket — immediate REST fallback
      clearTimeout(timer);
      (async () => {
        try {
          setProgress({ status: 'WebSocket unavailable, using REST…' });
          const res = await api.post(endpoints.analyze, { code, language });
          setResults(res.data as AnalysisResults);
        } catch (e) {
          setProgress({ status: 'Analysis failed via REST.' });
        } finally {
          setLoading(false);
        }
      })();
      return;
    }

    // If socket returns progress/results, clear the timer
    const clearOnProgress = (p: Progress) => {
      clearTimeout(timer);
      setProgress(p);
    };
    const clearOnResults = (r: AnalysisResults) => {
      clearTimeout(timer);
      setResults(r);
      setLoading(false);
      setProgress(null);
    };
    socket.on('progress', clearOnProgress);
    socket.on('results', clearOnResults);

    // Clean listeners for this invocation
    const cleanup = () => {
      socket.off('progress', clearOnProgress);
      socket.off('results', clearOnResults);
      clearTimeout(timer);
    };
    // Auto-clean after 10s
    setTimeout(cleanup, 10000);
  }, []);

  const reset = useCallback(() => {
    setResults(null);
    setProgress(null);
    setLoading(false);
  }, []);

  const value = useMemo(() => ({ results, setResults, progress, loading, analyzeViaSocket, reset }), [results, progress, loading, analyzeViaSocket, reset]);

  return <AnalysisContext.Provider value={value}>{children}</AnalysisContext.Provider>;
};

export const useAnalysis = () => {
  const ctx = useContext(AnalysisContext);
  if (!ctx) throw new Error('useAnalysis must be used within AnalysisProvider');
  return ctx;
};
