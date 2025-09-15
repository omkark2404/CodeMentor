// Shared TypeScript interfaces for CodeMentor

export type Severity = 'error' | 'warning' | 'info';

export interface Bug {
  id: string;
  line: number;
  message: string;
  severity: Severity;
  type: string;
}

export interface Fix {
  id: string;
  line: number;
  message: string;
  suggestion: string;
  severity: Severity;
}

export interface Suggestion {
  id: string;
  message: string;
  improvement: string;
  category: string;
}

export interface AnalysisResults {
  bugs: Bug[];
  fixes: Fix[];
  suggestions: Suggestion[];
  analysis_id?: number;
}

export interface User {
  id: number;
  username: string;
  token: string;
}

export interface Language {
  id: string;
  name: string;
  extension: string;
}
