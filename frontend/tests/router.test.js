import { describe, it, expect, beforeEach } from 'vitest';
import { setActivePinia, createPinia } from 'pinia';
import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '@/store/auth.js';

function buildTestRouter() {
  const router = createRouter({
    history: createWebHistory(),
    routes: [
      { path: '/login', component: { template: '<div>Login</div>' } },
      { path: '/', redirect: '/announcements' },
      { path: '/announcements', component: { template: '<div>List</div>' } },
    ],
  });
  router.beforeEach((to) => {
    const authStore = useAuthStore();
    if (to.path !== '/login' && !authStore.token) {
      return '/login';
    }
  });
  return router;
}

describe('Router Guards (TC-FE-009~010)', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    localStorage.clear();
  });

  it('redirects to /login when no token', async () => {
    const router = buildTestRouter();
    await router.push('/announcements');
    await router.isReady();
    expect(router.currentRoute.value.path).toBe('/login');
  });

  it('allows /login when no token', async () => {
    const router = buildTestRouter();
    await router.push('/login');
    await router.isReady();
    expect(router.currentRoute.value.path).toBe('/login');
  });
});
