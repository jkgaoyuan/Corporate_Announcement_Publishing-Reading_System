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
      <span v-if="readStats.total_users > 0">已读：{{ readStats.read_count }}/{{ readStats.total_users }} ({{ readStats.read_rate }}%)</span>
    </div>

    <div v-if="authStore.isDeptAdmin && readStats.total_users > 0" class="read-detail">
      <el-button link type="primary" @click="showUnreadUsers = !showUnreadUsers">
        {{ showUnreadUsers ? '收起' : '查看未读人员' }} ({{ unreadUsers.length }})
      </el-button>
      <el-button v-if="unreadUsers.length > 0" type="warning" size="small" @click="handleRemind" :loading="reminding">
        一键催读
      </el-button>
      <el-dropdown split-button type="primary" size="small" @click="exportExcel">
        导出 Excel
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item @click="exportExcel">导出 Excel</el-dropdown-item>
            <el-dropdown-item @click="exportCsv">导出 CSV</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
      <div v-if="showUnreadUsers" class="unread-table-wrap">
        <el-table :data="unreadUsers" size="small" max-height="300">
          <el-table-column prop="real_name" label="姓名" />
          <el-table-column prop="department_name" label="部门" />
        </el-table>
      </div>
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

    <div class="comments-section" v-if="announcement.id && announcement.status !== 'ARCHIVED'">
      <h4>评论</h4>

      <div class="comment-list" v-if="comments.length">
        <div v-for="comment in comments" :key="comment.id" class="comment-item">
          <div class="comment-header">
            <span class="comment-author">{{ comment.user_real_name || '匿名' }}</span>
            <span class="comment-time">{{ comment.created_at }}</span>
          </div>
          <div class="comment-body">{{ comment.content }}</div>
          <div class="comment-actions">
            <el-button
              link
              :type="comment.is_liked ? 'danger' : 'default'"
              size="small"
              @click="toggleLike(comment)"
            >
              <span v-if="comment.is_liked">❤️</span>
              <span v-else>🤍</span>
              <span class="like-count">{{ comment.like_count || 0 }}</span>
            </el-button>
          </div>
        </div>
      </div>
      <div v-else class="no-comments">暂无评论</div>

      <div class="comment-form" v-if="announcement.is_comment_enabled !== false">
        <el-input
          v-model="newComment"
          type="textarea"
          :rows="3"
          placeholder="发表评论..."
          maxlength="2000"
          show-word-limit
        />
        <el-button type="primary" @click="submitComment" :loading="submittingComment" class="submit-btn">
          发表
        </el-button>
      </div>
      <div v-else class="comments-disabled">该公告已关闭评论</div>
    </div>

    <div class="comments-section" v-if="announcement.id && announcement.status === 'ARCHIVED'">
      <h4>评论</h4>
      <div class="comments-disabled">该公告已归档，不再接受评论</div>
    </div>

    <el-divider />

    <el-button @click="router.back()">返回</el-button>
    <el-button
      v-if="announcement.status === 'PUBLISHED'"
      type="warning"
      @click="toggleArchive"
    >
      归档
    </el-button>
    <el-button
      v-if="announcement.status === 'ARCHIVED'"
      type="success"
      @click="toggleArchive"
    >
      取消归档
    </el-button>
  </el-card>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import DOMPurify from 'dompurify';
import { getAnnouncement, updateAnnouncement } from '@/api/announcement.js';
import { markAsRead, getReadStats, getUnreadUsers, remindUnread } from '@/api/readRecord.js';
import { listComments, createComment, likeComment, unlikeComment } from '@/api/comment.js';
import { useAuthStore } from '@/store/auth.js';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const announcement = ref({});
const loading = ref(false);
const comments = ref([]);
const newComment = ref('');
const submittingComment = ref(false);
const readStats = ref({ read_count: 0, total_users: 0, read_rate: 0 });
const showUnreadUsers = ref(false);
const unreadUsers = ref([]);
const reminding = ref(false);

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

const fetchComments = async () => {
  try {
    const res = await listComments(route.params.id);
    if (res.code === 200) {
      comments.value = res.data || [];
    }
  } catch (err) {
    // ignore comment fetch errors
  }
};

const submitComment = async () => {
  const content = newComment.value.trim();
  if (!content) {
    ElMessage.warning('请输入评论内容');
    return;
  }
  submittingComment.value = true;
  try {
    const res = await createComment(route.params.id, { content });
    if (res.code === 200) {
      ElMessage.success('评论发表成功');
      newComment.value = '';
      await fetchComments();
    } else {
      ElMessage.error(res.message || '评论发表失败');
    }
  } catch (err) {
    ElMessage.error(err || '评论发表失败');
  } finally {
    submittingComment.value = false;
  }
};

const toggleLike = async (comment) => {
  try {
    const api = comment.is_liked ? unlikeComment : likeComment;
    const res = await api(comment.id);
    if (res.code === 200) {
      comment.is_liked = res.data.liked;
      comment.like_count = comment.is_liked
        ? (comment.like_count || 0) + 1
        : Math.max((comment.like_count || 0) - 1, 0);
    }
  } catch (err) {
    ElMessage.error(err || '操作失败');
  }
};

const toggleArchive = async () => {
  const newStatus = announcement.value.status === 'ARCHIVED' ? 'PUBLISHED' : 'ARCHIVED';
  try {
    const res = await updateAnnouncement(route.params.id, { status: newStatus });
    if (res.code === 200) {
      ElMessage.success(newStatus === 'ARCHIVED' ? '归档成功' : '取消归档成功');
      announcement.value.status = newStatus;
    } else {
      ElMessage.error(res.message || '操作失败');
    }
  } catch (err) {
    ElMessage.error(err || '操作失败');
  }
};

const fetchReadStats = async () => {
  try {
    const res = await getReadStats(route.params.id);
    if (res.code === 200) {
      readStats.value = res.data || { read_count: 0, total_users: 0, read_rate: 0 };
    }
  } catch {
    // ignore
  }
};

const exportExcel = () => {
  const base = import.meta.env.VITE_API_BASE_URL || '';
  window.open(`${base}/api/exports/read-statistics?announcementId=${route.params.id}`, '_blank');
};

const exportCsv = () => {
  const base = import.meta.env.VITE_API_BASE_URL || '';
  window.open(`${base}/api/exports/read-statistics/csv?announcementId=${route.params.id}`, '_blank');
};

const recordRead = async () => {
  try {
    await markAsRead(route.params.id);
  } catch {
    // ignore errors
  }
};

const fetchUnreadUsers = async () => {
  try {
    const res = await getUnreadUsers(route.params.id);
    if (res.code === 200) {
      unreadUsers.value = res.data || [];
    }
  } catch {
    // ignore
  }
};

const handleRemind = async () => {
  reminding.value = true;
  try {
    const res = await remindUnread(route.params.id);
    if (res.code === 200) {
      ElMessage.success(`已向 ${res.data.reminded_count || unreadUsers.value.length} 位未读人员发送催读提醒`);
    } else {
      ElMessage.error(res.message || '催读失败');
    }
  } catch (err) {
    ElMessage.error(err || '催读失败');
  } finally {
    reminding.value = false;
  }
};

onMounted(async () => {
  await fetchAnnouncement();
  await recordRead();
  await fetchComments();
  await fetchReadStats();
  await fetchUnreadUsers();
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
.comments-section {
  margin-top: 24px;
}
.comments-section h4 {
  margin-bottom: 12px;
  font-size: 16px;
}
.comment-list {
  margin-bottom: 16px;
}
.comment-item {
  padding: 12px;
  background: #f5f7fa;
  border-radius: 4px;
  margin-bottom: 8px;
}
.comment-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 6px;
  font-size: 13px;
  color: #666;
}
.comment-author {
  font-weight: bold;
  color: #333;
}
.comment-body {
  font-size: 14px;
  line-height: 1.6;
  color: #333;
}
.no-comments,
.comments-disabled {
  color: #999;
  font-size: 14px;
  padding: 12px 0;
}
.comment-form {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.submit-btn {
  align-self: flex-end;
}

.comment-actions {
  margin-top: 6px;
}
.like-count {
  margin-left: 4px;
  font-size: 13px;
}

.read-detail {
  margin-top: 12px;
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.unread-table-wrap {
  width: 100%;
  margin-top: 8px;
}
</style>
