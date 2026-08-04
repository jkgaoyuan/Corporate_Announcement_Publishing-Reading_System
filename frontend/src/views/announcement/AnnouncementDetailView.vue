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

    <div class="content" v-if="sanitizedContent">
      <div v-html="sanitizedContent" />
    </div>
    <div class="content" v-else-if="announcement.summary">
      {{ announcement.summary }}
    </div>

    <div class="attachments" v-if="announcement.attachments?.length">
      <h4>附件</h4>
      <ul>
        <li v-for="att in announcement.attachments" :key="att.id">
          <a :href="downloadUrl(att.id)" target="_blank">{{ att.original_filename }}</a>
          <span class="file-size">({{ formatSize(att.file_size) }})</span>
        </li>
      </ul>
    </div>

    <el-divider />

    <el-button @click="router.back()">返回</el-button>
  </el-card>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import DOMPurify from 'dompurify';
import { getAnnouncement } from '@/api/announcement.js';
import { markAsRead } from '@/api/readRecord.js';

const route = useRoute();
const router = useRouter();
const announcement = ref({});
const loading = ref(false);

const sanitizedContent = computed(() => {
  const raw = announcement.value.content || '';
  return DOMPurify.sanitize(raw, {
    ALLOWED_TAGS: [
      'p', 'br', 'strong', 'b', 'em', 'i', 'u', 's', 'strike',
      'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
      'ul', 'ol', 'li',
      'a', 'img',
      'span', 'div',
      'blockquote', 'pre', 'code',
    ],
    ALLOWED_ATTR: ['href', 'title', 'src', 'alt', 'class', 'style', 'target'],
  });
});

const downloadUrl = (attachmentId) => {
  const base = import.meta.env.VITE_API_BASE_URL || '';
  return `${base}/api/attachments/${attachmentId}/download`;
};

const formatSize = (size) => {
  if (!size) return '0 B';
  if (size < 1024) return size + ' B';
  if (size < 1024 * 1024) return (size / 1024).toFixed(1) + ' KB';
  return (size / (1024 * 1024)).toFixed(1) + ' MB';
};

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
.attachments {
  margin: 16px 0;
}
.attachments h4 {
  margin-bottom: 8px;
  font-size: 16px;
}
.attachments ul {
  list-style: none;
  padding: 0;
}
.attachments li {
  padding: 6px 0;
  font-size: 14px;
}
.attachments a {
  color: #409eff;
  text-decoration: none;
}
.attachments a:hover {
  text-decoration: underline;
}
.file-size {
  color: #999;
  margin-left: 8px;
  font-size: 12px;
}
</style>
