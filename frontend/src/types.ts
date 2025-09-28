export interface Note {
  id: number;
  title: string;
  content: string;
  tags: string[];
  created_at: string;
  updated_at: string;
}

export interface NoteSearchResult {
  note: Note;
  score: number;
}

export interface CreateNotePayload {
  title: string;
  content: string;
  tags: string[];
}

export interface SearchPayload {
  query: string;
  top_k?: number;
}
