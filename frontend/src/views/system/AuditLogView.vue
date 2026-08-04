<template>
  <div class="audit-log-view">
    <el-card>
      <template #header>
        <span>审计日志</span>
      </template>

      <!-- 筛选区 -->
      <div class="filter-bar">
        <el-input
          v-model="filters.module"
          placeholder="模块"
          clearable
          style="width: 180px"
        />
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          value-format="YYYY-MM-DDTHH:mm:ss"
          style="width: 260px"
        />
        <el-button type="primary" @click="handleSearch">搜索</el-button>
        <el-button @click="resetFilters">重置</el-button>
      </div>

      <!-- 数据表格 -->
      <el-table :data="logs" v-loading="loading" style="width: 100%">
        <el-table-column prop="operation" label="操作" />
        <el-table-column prop="module" label="模块" />
        <el-table-column prop="request_url" label="请求 URL" show-overflow-tooltip />
        <el-table-column prop="request_method" label="HTTP 方法" width="100" />
        <el-table-column prop="ip" label="IP 地址" width="140" />
        <el-table-column prop="duration" label="耗时 (ms)" width="100" />
        <el-table-column prop="result" label="结果" width="80">
          <template #default="{ row }">
            <el-tag :type="row.result === 'SUCCESS' ? 'success' : 'danger'">
              {{ row.result }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.size"
        :total="pagination.total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        @size-change="handleSearch"
        @current-change="handleSearch"
        style="margin-top: 16px; justify-content: flex-end"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { ElMessage } from 'element-plus';
import { getAuditLogs } from '@/api/auditLog.js';

const loading = ref(false);
const logs = ref([]);
const filters = ref({
  module: '',
});
const dateRange = ref([]);
const pagination = ref({
  page: 0,
  size: 20,
  total: 0,
});

function formatDate(dateStr) {
  if (!dateStr) return '';
  const d = new Date(dateStr);
  return d.toLocaleString('zh-CN');
}

async function fetchLogs() {
  loading.value = true;
  try {
    const params = {
      module: filters.value.module || undefined,
      page: pagination.value.page,
      size: pagination.value.size,
    };
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0];
      params.end_date = dateRange.value[1];
    }
    const res = await getAuditLogs(params);
    const data = res.data || {};
    logs.value = data.items || [];
    pagination.value.total = data.total || 0;
  } catch (err) {
    ElMessage.error(err || '获取审计日志失败');
  } finally {
    loading.value = false;
  }
}

function handleSearch() {
  pagination.value.page = 0;
  fetchLogs();
}

function resetFilters() {
  filters.value.module = '';
  dateRange.value = [];
  pagination.value.page = 0;
  fetchLogs();
}

onMounted(fetchLogs);
</script>

<style scoped>
.audit-log-view {
  padding: 16px;
}
.filter-bar {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}
</style>
