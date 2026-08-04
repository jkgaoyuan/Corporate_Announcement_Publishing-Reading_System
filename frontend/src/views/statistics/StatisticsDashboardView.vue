<template>
  <div class="statistics-dashboard" v-loading="loading">
    <!-- 统计卡片 -->
    <el-row :gutter="16">
      <el-col :span="6">
        <el-card>
          <div class="stat-card">
            <div class="stat-value">{{ stats.total_announcements }}</div>
            <div class="stat-label">公告总数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-card">
            <div class="stat-value">{{ stats.total_readers }}</div>
            <div class="stat-label">阅读总人数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-card">
            <div class="stat-value">{{ stats.avg_read_rate }}%</div>
            <div class="stat-label">平均阅读率</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-card">
            <div class="stat-value">{{ unreadCount }}</div>
            <div class="stat-label">未读人数</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 趋势图 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>近 30 天趋势</span>
          </template>
          <div ref="trendChart" style="height: 300px"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 部门阅读率 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>各部门阅读率</span>
          </template>
          <div ref="deptChart" style="height: 300px"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue';
import * as echarts from 'echarts';
import { ElMessage } from 'element-plus';
import { getDashboard } from '@/api/statistics.js';

const loading = ref(false);
const stats = ref({
  total_announcements: 0,
  total_readers: 0,
  avg_read_rate: 0,
  trend: [],
  department_rates: [],
});

const unreadCount = computed(() => {
  const total = stats.value.department_rates.reduce((sum, d) => sum + d.total_users, 0);
  const readers = stats.value.total_readers;
  return Math.max(0, total - readers);
});

const trendChart = ref(null);
const deptChart = ref(null);
let trendChartInstance = null;
let deptChartInstance = null;

async function fetchData() {
  loading.value = true;
  try {
    const res = await getDashboard();
    stats.value = res.data || {};
    nextTick(() => initCharts());
  } catch (err) {
    ElMessage.error(err || '获取统计数据失败');
  } finally {
    loading.value = false;
  }
}

function initCharts() {
  if (trendChart.value) {
    trendChartInstance = echarts.init(trendChart.value);
    const dates = stats.value.trend.map((t) => t.date);
    const published = stats.value.trend.map((t) => t.published_count);
    const reads = stats.value.trend.map((t) => t.read_count);
    trendChartInstance.setOption({
      tooltip: { trigger: 'axis' },
      legend: { data: ['发布公告数', '阅读数'] },
      xAxis: { type: 'category', data: dates },
      yAxis: { type: 'value' },
      series: [
        { name: '发布公告数', type: 'line', data: published, smooth: true },
        { name: '阅读数', type: 'line', data: reads, smooth: true },
      ],
    });
  }

  if (deptChart.value) {
    deptChartInstance = echarts.init(deptChart.value);
    const depts = stats.value.department_rates.map((d) => d.department_name);
    const rates = stats.value.department_rates.map((d) => d.read_rate);
    deptChartInstance.setOption({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      xAxis: { type: 'category', data: depts },
      yAxis: { type: 'value', max: 100, axisLabel: { formatter: '{value}%' } },
      series: [
        {
          name: '阅读率',
          type: 'bar',
          data: rates,
          itemStyle: { color: '#409EFF' },
        },
      ],
    });
  }
}

function handleResize() {
  trendChartInstance?.resize();
  deptChartInstance?.resize();
}

onMounted(() => {
  fetchData();
  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  window.removeEventListener('resize', handleResize);
  trendChartInstance?.dispose();
  deptChartInstance?.dispose();
});
</script>

<style scoped>
.statistics-dashboard {
  padding: 16px;
}
.stat-card {
  text-align: center;
}
.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}
.stat-label {
  margin-top: 8px;
  font-size: 14px;
  color: #909399;
}
.chart-row {
  margin-top: 16px;
}
</style>
