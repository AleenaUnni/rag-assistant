import { api } from './client';

export interface Workspace {
  id: string;
  name: string;
  created_at: string;
}

export const workspacesApi = {
  list: () => api.get<Workspace[]>('/workspaces'),

  create: (data: { name: string }) =>
    api.post<Workspace>('/workspaces', data),

  get: (id: string) => api.get<Workspace>(`/workspaces/${id}`),

  delete: (id: string) => api.delete<void>(`/workspaces/${id}`),
};
