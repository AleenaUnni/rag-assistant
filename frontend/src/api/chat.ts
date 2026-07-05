import { api } from './client';

export interface Citation {
  source: string;
  chunk_id: string;
  text: string;
}

export interface ChatResponse {
  response: string;
  citations: Citation[];
}

export interface ChatMessage {
  id: string;
  role: string;
  content: string;
  citations: Citation[];
  created_at: string;
}

export const chatApi = {
  list: (workspaceId: string) =>
    api.get<ChatMessage[]>(`/workspaces/${workspaceId}/chat`),

  send: (workspaceId: string, message: string) =>
    api.post<ChatResponse>(`/workspaces/${workspaceId}/chat`, { message }),
};
