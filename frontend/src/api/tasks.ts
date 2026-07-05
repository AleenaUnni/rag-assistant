import { api } from './client';

export interface Task {
  id: string;
  title: string;
  description: string;
  completed: boolean;
}

export const tasksApi = {
  list: (workspaceId: string) =>
    api.get<Task[]>(`/workspaces/${workspaceId}/tasks`),
};
