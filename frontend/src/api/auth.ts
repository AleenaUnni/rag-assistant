import { api } from './client';

export interface AuthResponse {
  access_token: string;
  user_id: string;
  email: string;
  display_name: string;
}

export interface UserResponse {
  id: string;
  email: string;
  display_name: string;
}

export const authApi = {
  signup: (data: { email: string; password: string; display_name?: string }) =>
    api.post<AuthResponse>('/auth/signup', data),

  login: (data: { email: string; password: string }) =>
    api.post<AuthResponse>('/auth/login', data),

  me: () => api.get<UserResponse>('/auth/me'),
};
