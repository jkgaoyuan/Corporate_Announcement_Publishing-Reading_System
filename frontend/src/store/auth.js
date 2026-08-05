import { defineStore } from 'pinia';
import { login as loginApi, getCurrentUser, logout as logoutApi } from '@/api/auth.js';

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    user: null,
  }),
  getters: {
    isLoggedIn: (state) => !!state.token,
    roles: (state) => {
      if (!state.user || !state.user.roles) return [];
      return state.user.roles.map((r) => r.code);
    },
    isAdmin: (state) => {
      const roles = state.user?.roles?.map((r) => r.code) || [];
      return roles.includes('ROLE_SYS_ADMIN');
    },
    isDeptAdmin: (state) => {
      const roles = state.user?.roles?.map((r) => r.code) || [];
      return roles.includes('ROLE_DEPT_ADMIN') || roles.includes('ROLE_SYS_ADMIN');
    },
  },
  actions: {
    async login(credentials) {
      const res = await loginApi(credentials);
      this.token = res.data.token;
      localStorage.setItem('token', this.token);
      return res;
    },
    async fetchUser() {
      const res = await getCurrentUser();
      this.user = res.data;
      return res;
    },
    async logout() {
      try {
        await logoutApi();
      } catch {
        // ignore server errors
      }
      this.token = '';
      this.user = null;
      localStorage.removeItem('token');
    },
  },
});
