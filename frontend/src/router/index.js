import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '@/store/auth.js';
import LoginView from '@/views/login/LoginView.vue';

const routes = [
  { path: '/login', name: 'Login', component: LoginView, meta: { public: true } },
  { path: '/', redirect: '/announcements' },
  { path: '/announcements', component: () => import('@/views/announcement/AnnouncementListView.vue'), meta: { roles: [] } },
  { path: '/announcements/create', component: () => import('@/views/announcement/AnnouncementFormView.vue'), meta: { roles: ['ROLE_DEPT_ADMIN', 'ROLE_SYS_ADMIN'] } },
  { path: '/announcements/:id', component: () => import('@/views/announcement/AnnouncementDetailView.vue'), meta: { roles: [] } },
  { path: '/categories', component: () => import('@/views/category/CategoryListView.vue'), meta: { roles: ['ROLE_SYS_ADMIN'] } },
  { path: '/statistics', component: () => import('@/views/statistics/StatisticsDashboardView.vue'), meta: { roles: ['ROLE_DEPT_ADMIN', 'ROLE_SYS_ADMIN'] } },
  { path: '/system/audit-logs', component: () => import('@/views/system/AuditLogView.vue'), meta: { roles: ['ROLE_SYS_ADMIN'] } },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to) => {
  const authStore = useAuthStore();
  if (to.meta?.public) {
    return true;
  }
  if (!authStore.token) {
    return '/login';
  }
  const requiredRoles = to.meta?.roles || [];
  if (requiredRoles.length > 0) {
    const userRoles = authStore.roles;
    const hasRole = requiredRoles.some((r) => userRoles.includes(r));
    if (!hasRole) {
      return '/announcements';
    }
  }
});

export default router;
