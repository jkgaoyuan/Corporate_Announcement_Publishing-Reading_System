<template>
  <el-container style="height: 100vh">
    <el-aside width="200px">
      <div class="sidebar-header">
        <span class="app-title">📢 公告系统</span>
      </div>
      <el-menu :router="true" :default-active="$route.path">
        <el-menu-item index="/announcements">公告列表</el-menu-item>
        <el-menu-item v-if="authStore.isDeptAdmin" index="/announcements/create">发布公告</el-menu-item>
        <el-menu-item v-if="authStore.isAdmin" index="/categories">分类管理</el-menu-item>
        <el-menu-item v-if="authStore.isDeptAdmin" index="/statistics">统计看板</el-menu-item>
        <el-menu-item v-if="authStore.isAdmin" index="/system/audit-logs">审计日志</el-menu-item>
      </el-menu>
      <div class="sidebar-footer">
        <div v-if="authStore.user" class="user-info">
          <el-avatar :size="28" :icon="UserFilled" />
          <span class="user-name">{{ authStore.user.real_name || authStore.user.username }}</span>
        </div>
        <el-button type="danger" size="small" @click="handleLogout" style="width: 100%">
          退出登录
        </el-button>
      </div>
    </el-aside>
    <el-main>
      <router-view />
    </el-main>
  </el-container>

  <el-dialog v-model="unreadDialogVisible" title="您有未读公告" width="500px">
    <div v-if="unreadAnnouncements.length">
      <div
        v-for="item in unreadAnnouncements"
        :key="item.id"
        class="unread-item"
        @click="goToAnnouncement(item.id)"
      >
        <el-tag v-if="item.priority === 'URGENT'" type="danger" size="small">紧急</el-tag>
        <el-tag v-else-if="item.priority === 'TOP'" type="warning" size="small">置顶</el-tag>
        <span class="unread-title">{{ item.title }}</span>
        <span class="unread-time">{{ item.created_at }}</span>
      </div>
    </div>
    <div v-else class="no-unread">暂无未读公告</div>
    <template #footer>
      <el-button @click="unreadDialogVisible = false">稍后查看</el-button>
      <el-button type="primary" @click="unreadDialogVisible = false">我知道了</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router';
import { onMounted, onUnmounted, ref } from 'vue';
import { ElNotification, ElMessageBox } from 'element-plus';
import { UserFilled } from '@element-plus/icons-vue';
import { getLatestAnnouncements, getUnreadPopup } from '@/api/announcement.js';
import { useAuthStore } from '@/store/auth.js';

const $route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const seenIds = ref(new Set());
let pollTimer = null;
const unreadDialogVisible = ref(false);
const unreadAnnouncements = ref([]);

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

const fetchUnreadPopup = async () => {
  try {
    const res = await getUnreadPopup(5);
    if (res.code === 200 && res.data && res.data.length > 0) {
      unreadAnnouncements.value = res.data;
      unreadDialogVisible.value = true;
    }
  } catch {
    // ignore popup errors
  }
};

const goToAnnouncement = (id) => {
  unreadDialogVisible.value = false;
  router.push(`/announcements/${id}`);
};

const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    });
  } catch {
    return;
  }
  await authStore.logout();
  router.push('/login');
};

onMounted(() => {
  if (authStore.token && !authStore.user) {
    authStore.fetchUser().catch(() => {
      authStore.logout();
      router.push('/login');
    });
  }
  if ($route.path !== '/login') {
    checkNewAnnouncements();
    pollTimer = setInterval(checkNewAnnouncements, 60000);
    fetchUnreadPopup();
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

.sidebar-header {
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-bottom: 1px solid #e4e7ed;
  background: #fff;
}
.app-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.sidebar-footer {
  position: absolute;
  bottom: 0;
  left: 0;
  width: 200px;
  padding: 12px 16px;
  box-sizing: border-box;
  border-top: 1px solid #e4e7ed;
  background: #fff;
}
.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  font-size: 13px;
  color: #606266;
}
.user-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 120px;
}

.unread-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.2s;
}
.unread-item:hover {
  background: #f5f7fa;
}
.unread-title {
  flex: 1;
  font-size: 14px;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.unread-time {
  font-size: 12px;
  color: #909399;
}
.no-unread {
  text-align: center;
  color: #909399;
  padding: 20px;
}
</style>
