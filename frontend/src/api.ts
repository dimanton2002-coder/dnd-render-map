import { Location, User } from './types';
const API = import.meta.env.VITE_API_URL || '';
let userId = localStorage.getItem('dnd_user_id') || 'dev-master';
export function setUserId(id: string){ userId = id; localStorage.setItem('dnd_user_id', id); }
async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(`${API}${path}`, { ...options, headers: { 'Content-Type': 'application/json', 'x-dnd-user-id': userId, ...(options.headers || {}) }});
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}
export const api = {
  auth: async (): Promise<User> => request('/api/auth/telegram', { method: 'POST', body: JSON.stringify({ dev_name: 'Dev Master' }) }),
  me: async (): Promise<User> => request('/api/me'),
  list: async (): Promise<Location[]> => request('/api/locations'),
  create: async (loc: Omit<Location,'id'>): Promise<Location> => request('/api/locations', { method: 'POST', body: JSON.stringify(loc) }),
  update: async (id: number, loc: Partial<Location>): Promise<Location> => request(`/api/locations/${id}`, { method: 'PATCH', body: JSON.stringify(loc) }),
  remove: async (id: number): Promise<{ok:boolean}> => request(`/api/locations/${id}`, { method: 'DELETE' }),
};
