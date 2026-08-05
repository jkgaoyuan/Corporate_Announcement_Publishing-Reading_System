<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <span>公告列表</span>
        <el-button type="primary" @click="$router.push('/announcements/create')">发布公告</el-button>
      </div>
    </template>

    <el-tabs v-model="activeStatus" @tab-change="handleStatusChange">
      <el-tab-pane label="已发布" name="PUBLISHED" />
      <el-tab-pane label="已归档" name="ARCHIVED" />
    </el-tabs>

    <div class="search-bar">
      <el-input
        v-model="search.keyword"
        placeholder="搜索标题或内容"
        clearable
        style="width: 220px"
        @keyup.enter="handleSearch"
      />
      <el-select v-model="search.category_id" placeholder="分类" clearable style="width: 140px">
        <el-option
          v-for="cat in categories"
          :key="cat.id"
          :label="cat.name"
          :value="cat.id"
        />
      </el-select>
      <el-select v-model="search.priority" placeholder="优先级" clearable style="width: 120px">
        <el-option label="普通" value="NORMAL" />
        <el-option label="紧急" value="URGENT" />
        <el-option label="置顶" value="TOP" />
      </el-select>
      <el-date-picker
        v-model="search.dateRange"
        type="daterange"
        range-separator="至"
        start-placeholder="开始日期"
        end-placeholder="结束日期"
        value-format="YYYY-MM-DD"
        style="width: 260px"
      />
      <el-button type="primary" @click="handleSearch">搜索</el-button>
      <el-button @click="resetSearch">重置</el-button>
    </div>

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
import { ref, onMounted, reactive } from 'vue';
import { ElMessage } from 'element-plus';
import { getAnnouncements } from '@/api/announcement.js';
import { getCategories } from '@/api/category.js';

const announcements = ref([]);
const loading = ref(false);
const total = ref(0);
const page = ref(1);
const categories = ref([]);
const activeStatus = ref('PUBLISHED');
const search = reactive({
  keyword: '',
  category_id: null,
  priority: null,
  dateRange: [],
});

const priorityType = (priority) => {
  const map = { NORMAL: 'info', URGENT: 'danger', TOP: 'warning' };
  return map[priority] || 'info';
};

const priorityLabel = (priority) => {
  const map = { NORMAL: '普通', URGENT: '紧急', TOP: '置顶' };
  return map[priority] || priority;
};

const fetchCategories = async () => {
  try {
    const res = await getCategories();
    if (res.code === 200) {
      categories.value = res.data || [];
    }
  } catch {
    // ignore
  }
};

const fetchAnnouncements = async () => {
  loading.value = true;
  try {
    const params = {
      skip: (page.value - 1) * 10,
      limit: 10,
      status: activeStatus.value,
    };
    if (search.keyword) params.keyword = search.keyword;
    if (search.category_id) params.category_id = search.category_id;
    if (search.priority) params.priority = search.priority;
    if (search.dateRange && search.dateRange.length === 2) {
      params.start_date = search.dateRange[0];
      params.end_date = search.dateRange[1];
    }

    const res = await getAnnouncements(params);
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

const handleSearch = () => {
  page.value = 1;
  fetchAnnouncements();
};

const resetSearch = () => {
  search.keyword = '';
  search.category_id = null;
  search.priority = null;
  search.dateRange = [];
  page.value = 1;
  fetchAnnouncements();
};

const handlePageChange = (newPage) => {
  page.value = newPage;
  fetchAnnouncements();
};

const handleStatusChange = () => {
  page.value = 1;
  fetchAnnouncements();
};

onMounted(() => {
  fetchCategories();
  fetchAnnouncements();
});
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.search-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}
</style>
