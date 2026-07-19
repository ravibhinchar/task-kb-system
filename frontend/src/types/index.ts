export type Role = 'admin' | 'user';

export interface AuthUser {
  userId: number;
  name: string;
  role: Role;
  token: string;
}

export interface Document {
  id: number;
  filename: string;
  file_type: string;
  uploaded_by: number;
  uploaded_at: string;
  chunk_count: number;
}

export interface SearchResultItem {
  document_id: number;
  filename: string;
  chunk_text: string;
  score: number;
}

export interface SearchResponse {
  query: string;
  results: SearchResultItem[];
}

export type TaskStatus = 'pending' | 'completed';

export interface Task {
  id: number;
  title: string;
  description: string | null;
  status: TaskStatus;
  assigned_to: number;
  created_by: number;
  created_at: string;
  updated_at: string;
}

export interface UserOut {
  id: number;
  name: string;
  email: string;
  role: Role;
}

export interface AnalyticsResponse {
  total_tasks: number;
  completed_tasks: number;
  pending_tasks: number;
  total_documents: number;
  total_searches: number;
  most_searched_queries: { query_text: string; count: number }[];
}
