import { Language } from '@/types';

export const LANGUAGES: Language[] = [
  { id: 'c', name: 'C', extension: 'c' },
  { id: 'cpp', name: 'C++', extension: 'cpp' },
  { id: 'csharp', name: 'C#', extension: 'cs' },
  { id: 'python', name: 'Python', extension: 'py' },
  { id: 'java', name: 'Java', extension: 'java' },
  { id: 'javascript', name: 'JavaScript', extension: 'js' },
  { id: 'r', name: 'R', extension: 'r' },
  { id: 'rust', name: 'Rust', extension: 'rs' }
];

export const BACKEND_URL = (import.meta as any).env?.VITE_BACKEND_URL || 'http://localhost:5000';
