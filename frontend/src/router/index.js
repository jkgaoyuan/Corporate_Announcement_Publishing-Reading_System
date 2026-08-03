import { createRouter, createWebHistory } from 'vue-router';

const routes = [
  {
    path: '/',
    component: {
      template: '<div><h1>公司公告发布与阅读系统</h1><p>Frontend is running</p></div>',
    },
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
