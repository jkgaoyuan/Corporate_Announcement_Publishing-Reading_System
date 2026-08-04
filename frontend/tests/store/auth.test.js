import { describe, it, expect, vi, beforeEach } from 'vitest';
import { setActivePinia, createPinia } from 'pinia';
import { useAuthStore } from '@/store/auth.js';

vi.mock('@/api/auth.js', () => ({
  login: vi.fn(),
  getCurrentUser: vi.fn(),
}));

import { login, getCurrentUser } from '@/api/auth.js';

describe('Auth Store (TC-FE-005~008)', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    vi.clearAllMocks();
    localStorage.clear();
  });

  it('login stores token and persists to localStorage', async () => {
    login.mockResolvedValue({ code: 200, data: { token: 'abc123' } });
    const store = useAuthStore();
    await store.login({ username: 'admin', password: 'pass' });
    expect(store.token).toBe('abc123');
    expect(localStorage.getItem('token')).toBe('abc123');
  });

  it('logout clears state and localStorage', () => {
    const store = useAuthStore();
    store.token = 'abc';
    store.user = { id: 1 };
    localStorage.setItem('token', 'abc');
    store.logout();
    expect(store.token).toBe('');
    expect(store.user).toBeNull();
    expect(localStorage.getItem('token')).toBeNull();
  });

  it('fetchUser updates state.user', async () => {
    getCurrentUser.mockResolvedValue({
      code: 200,
      data: { id: 1, username: 'admin' },
    });
    const store = useAuthStore();
    await store.fetchUser();
    expect(store.user).toEqual({ id: 1, username: 'admin' });
  });

  it('login failure does not modify state', async () => {
    login.mockRejectedValue(new Error('fail'));
    const store = useAuthStore();
    await expect(store.login({ username: 'x', password: 'y' })).rejects.toThrow();
    expect(store.token).toBe('');
    expect(localStorage.getItem('token')).toBeNull();
  });
});
