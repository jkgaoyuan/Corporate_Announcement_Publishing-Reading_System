<template>
  <el-container style="height: 100vh">
    <el-aside width="200px">
      <el-menu :router="true" :default-active="$route.path">
        <el-menu-item index="/announcements">公告列表</el-menu-item>
        <el-menu-item index="/announcements/create">发布公告</el-menu-item>
        <el-menu-item index="/categories">分类管理</el-menu-item>
      </el-menu>
    </el-aside>
    <el-main>
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { useRoute } from 'vue-router';
const $route = useRoute();
</script>

<style>
body {
  margin: 0;
}
</style>
