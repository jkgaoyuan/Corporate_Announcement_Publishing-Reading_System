<template>
  <el-container style="height: 100vh">
    <el-aside width="200px">
      <el-menu :router="true" :default-active="$route.path">
        <el-menu-item index="/announcements">公告列表</el-menu-item>
        <el-menu-item index="/announcements/create">发布公告</el-menu-item>
        <el-menu-item index="/categories">分类管理</el-menu-item>
        <el-menu-item index="/statistics">统计看板</el-menu-item>
        <el-menu-item index="/system/audit-logs">审计日志</el-menu-item>
      </el-menu>
    </el-aside>
    <el-main>
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { useRoute } from 'vue-router';
import { onMounted, onUnmounted, ref } from 'vue';
import { ElNotification } from 'element-plus';
import { getLatestAnnouncements } from '@/api/announcement.js';

const $route = useRoute();
const seenIds = ref(new Set());
let pollTimer = null;

const checkNewAnnouncements = async () => {
  try {
    const res = await getLatestAnnouncements(5);
    if (res.code !== 200 || !res.data) return;
    const items = res.data;
    for (const item of items) {
      if (!seenIds.value.has(item.id)) {
        seenIds.value.add(item.id);
        ElNotification({
          title: '新公告',
          message: item.title,
          type: 'info',
          duration: 5000,
        });
      }
    }
  } catch {
    // ignore polling errors
  }
};

onMounted(() => {
  if ($route.path !== '/login') {
    checkNewAnnouncements();
    pollTimer = setInterval(checkNewAnnouncements, 60000);
  }
});

onUnmounted(() => {
  if (pollTimer) clearInterval(pollTimer);
});
</script>

<style>
body {
  margin: 0;
}
</style>
