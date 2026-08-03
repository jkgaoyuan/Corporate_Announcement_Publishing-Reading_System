<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <span>公告列表</span>
        <el-button type="primary" @click="$router.push('/announcements/create')">发布公告</el-button>
      </div>
    </template>

    <el-table :data="announcements" v-loading="loading" style="width: 100%">
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="category_name" label="分类" />
      <el-table-column prop="publisher_real_name" label="发布人" />
      <el-table-column prop="priority" label="优先级">
        <template #default="{ row }">
          <el-tag :type="priorityType(row.priority)">{{ priorityLabel(row.priority) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="发布时间" />
      <el-table-column label="操作" width="100">
        <template #default="{ row }">
          <el-button size="small" @click="$router.push(`/announcements/${row.id}`)">查看</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-if="total > 0"
      background
      layout="prev, pager, next"
      :total="total"
      :page-size="10"
      :current-page="page"
      @current-change="handlePageChange"
      style="margin-top: 16px; justify-content: flex-end;"
    />
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { ElMessage } from 'element-plus';
import { getAnnouncements } from '@/api/announcement.js';

const announcements = ref([]);
const loading = ref(false);
const total = ref(0);
const page = ref(1);

const priorityType = (priority) => {
  const map = { NORMAL: 'info', URGENT: 'danger', TOP: 'warning' };
  return map[priority] || 'info';
};

const priorityLabel = (priority) => {
  const map = { NORMAL: '普通', URGENT: '紧急', TOP: '置顶' };
  return map[priority] || priority;
};

const fetchAnnouncements = async () => {
  loading.value = true;
  try {
    const res = await getAnnouncements({
      skip: (page.value - 1) * 10,
      limit: 10,
    });
    if (res.code === 200) {
      announcements.value = res.data.items || [];
      total.value = res.data.total || 0;
    } else {
      ElMessage.error(res.message || '获取公告列表失败');
    }
  } catch (err) {
    ElMessage.error(err || '获取公告列表失败');
  } finally {
    loading.value = false;
  }
};

const handlePageChange = (newPage) => {
  page.value = newPage;
  fetchAnnouncements();
};

onMounted(() => {
  fetchAnnouncements();
});
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
