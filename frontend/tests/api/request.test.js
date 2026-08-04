import { describe, it, expect, vi, beforeEach } from 'vitest';
import { setActivePinia, createPinia } from 'pinia';
import { useAuthStore } from '@/store/auth.js';
import request from '@/api/request.js';

describe('API Request Client (TC-FE-001~004)', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
  });

  it('has correct baseURL and timeout', () => {
    expect(request.defaults.baseURL).toBe('/api');
    expect(request.defaults.timeout).toBe(10000);
  });

  it('attaches Bearer token when present', () => {
    const store = useAuthStore();
    store.token = 'test-token';
    const config = { headers: {} };
    const result = request.interceptors.request.handlers[0].fulfilled(config);
    expect(result.headers.Authorization).toBe('Bearer test-token');
  });

  it('does not attach Authorization when token is empty', () => {
    const store = useAuthStore();
    store.token = '';
    const config = { headers: {} };
    const result = request.interceptors.request.handlers[0].fulfilled(config);
    expect(result.headers.Authorization).toBeUndefined();
  });

  it('401 response triggers logout and redirect to /login', async () => {
    const store = useAuthStore();
    store.token = 'old-token';
    const logoutSpy = vi.spyOn(store, 'logout');

    const error = { response: { status: 401 } };
    await expect(
      request.interceptors.response.handlers[0].rejected(error)
    ).rejects.toBeTruthy();
    expect(logoutSpy).toHaveBeenCalled();
    expect(window.location.href).toBe('/login');
  });

  it('returns error message from response data', async () => {
    const error = { response: { data: { message: 'Server Error' } } };
    await expect(
      request.interceptors.response.handlers[0].rejected(error)
    ).rejects.toBe('Server Error');
  });

  it('returns default message when no response data', async () => {
    const error = {};
    await expect(
      request.interceptors.response.handlers[0].rejected(error)
    ).rejects.toBe('请求失败');
  });
});
