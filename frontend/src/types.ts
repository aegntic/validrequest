export interface ContactData {
  full_name?: string;
  company?: string;
  job_title?: string;
  location?: string;
  email_addresses?: string[];
  phone_numbers?: string[];
  social_profiles?: { [key: string]: string };
  sources?: string[];
  last_updated?: string;
  confidence_score?: number;
}

export interface SearchResult {
  search_id: string;
  query: string;
  status: 'pending' | 'processing' | 'completed' | 'failed' | 'cached';
  search_time?: number;
  cached?: boolean;
  data?: ContactData;
  error?: string;
  timestamp?: string;
}

export interface SearchHistoryItem {
  id: string;
  query: string;
  timestamp: string;
  resultCount: number;
}

export interface WebSocketMessage {
  type: 'search_update' | 'error' | 'pong';
  search_id?: string;
  status?: string;
  results?: any;
  message?: string;
  timestamp?: string;
}