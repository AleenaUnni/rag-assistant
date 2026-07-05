import { api } from './client';

export interface ToolCall {
  id: string;
  workspace_id: string;
  tool_name: string;
  arguments: Record<string, unknown>;
  result: Record<string, unknown>;
  status: string;
  created_at: string;
}

export const toolsApi = {
  list: (workspaceId: string) =>
    api.get<ToolCall[]>(`/workspaces/${workspaceId}/tools`),
};
