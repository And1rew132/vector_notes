import type { CreateNotePayload, Note, NoteSearchResult, SearchPayload } from '../types';

const DEFAULT_BASE_URL = '/api';
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? DEFAULT_BASE_URL;

type RequestOptions = Omit<RequestInit, 'body'> & { body?: unknown };

async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const url = `${API_BASE_URL}${path}`;
  const headers = new Headers(options.headers ?? {});
  let body: BodyInit | undefined;

  if (options.body !== undefined) {
    headers.set('Content-Type', 'application/json');
    body = JSON.stringify(options.body);
  }

  const response = await fetch(url, {
    ...options,
    headers,
    body,
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed: ${response.status}`);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export const api = {
  listNotes: () => request<Note[]>('/notes'),
  createNote: (payload: CreateNotePayload) => request<Note>('/notes', { method: 'POST', body: payload }),
  deleteNote: (id: number) => request<void>(`/notes/${id}`, { method: 'DELETE' }),
  searchNotes: (payload: SearchPayload) => request<NoteSearchResult[]>('/notes/search', { method: 'POST', body: payload }),
  similarNotes: (id: number, top_k = 5) => request<NoteSearchResult[]>(`/notes/${id}/similar?top_k=${top_k}`, { method: 'GET' }),
};
