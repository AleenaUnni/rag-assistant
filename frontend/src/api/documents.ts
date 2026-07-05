import { api } from './client';

export interface Document {
  id: string;
  workspace_id: string;
  filename: string;
  status: string;
  uploaded_at: string;
}

export const documentsApi = {
  list: (workspaceId: string) =>
    api.get<Document[]>(`/workspaces/${workspaceId}/documents`),

  upload: (workspaceId: string, file: File) => {
    const form = new FormData();
    form.append('file', file);
    return api.post<Document>(`/workspaces/${workspaceId}/documents`, form);
  },

  delete: (workspaceId: string, docId: string) =>
    api.delete<void>(`/workspaces/${workspaceId}/documents/${docId}`),
};
