<template>
  <el-card v-loading="loading">
    <template #header>
      <div class="card-header">
        <span>{{ announcement.title || '公告详情' }}</span>
      </div>
    </template>

    <div class="meta">
      <span>发布人：{{ announcement.publisher_real_name }}</span>
      <span>发布时间：{{ announcement.created_at }}</span>
      <span>阅读数：{{ announcement.view_count }}</span>
    </div>

    <el-divider />

    <div class="content" v-if="announcement.content">
      <div v-html="announcement.content" />
    </div>
    <div class="content" v-else-if="announcement.summary">
      {{ announcement.summary }}
    </div>

    <el-divider />

    <el-button @click="router.back()">返回</el-button>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import { getAnnouncement } from '@/api/announcement.js';
import { markAsRead } from '@/api/readRecord.js';

const route = useRoute();
const router = useRouter();
const announcement = ref({});
const loading = ref(false);

const fetchAnnouncement = async () => {
  loading.value = true;
  try {
    const res = await getAnnouncement(route.params.id);
    if (res.code === 200) {
      announcement.value = res.data || {};
    } else {
      ElMessage.error(res.message || '获取公告详情失败');
    }
  } catch (err) {
    ElMessage.error(err || '获取公告详情失败');
  } finally {
    loading.value = false;
  }
};

const recordRead = async () => {
  try {
    await markAsRead(route.params.id);
  } catch {
    // ignore errors
  }
};

onMounted(async () => {
  await fetchAnnouncement();
  await recordRead();
});
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.meta {
  display: flex;
  gap: 24px;
  color: #666;
  font-size: 14px;
}
.content {
  line-height: 1.8;
  font-size: 15px;
}
</style>
