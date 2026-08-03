<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <span>公告分类管理</span>
        <el-button type="primary" @click="handleAdd">新增分类</el-button>
      </div>
    </template>

    <el-table :data="categories" v-loading="loading" style="width: 100%">
      <el-table-column prop="name" label="名称" />
      <el-table-column prop="code" label="编码" />
      <el-table-column prop="sort_order" label="排序" />
      <el-table-column prop="status" label="状态" />
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button size="small" @click="handleEdit(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="80px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入分类名称" />
        </el-form-item>
        <el-form-item label="编码" prop="code">
          <el-input v-model="form.code" placeholder="请输入分类编码" />
        </el-form-item>
        <el-form-item label="排序" prop="sort_order">
          <el-input-number v-model="form.sort_order" :min="0" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import {
  getCategories,
  createCategory,
  updateCategory,
  deleteCategory,
} from '@/api/category.js';

const categories = ref([]);
const loading = ref(false);
const dialogVisible = ref(false);
const dialogTitle = ref('');
const submitting = ref(false);
const formRef = ref(null);
const isEdit = ref(false);
const editId = ref(null);

const form = reactive({
  name: '',
  code: '',
  sort_order: 0,
});

const rules = {
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入编码', trigger: 'blur' }],
};

const resetForm = () => {
  form.name = '';
  form.code = '';
  form.sort_order = 0;
  isEdit.value = false;
  editId.value = null;
};

const fetchCategories = async () => {
  loading.value = true;
  try {
    const res = await getCategories();
    if (res.code === 200) {
      categories.value = res.data || [];
    } else {
      ElMessage.error(res.message || '获取分类列表失败');
    }
  } catch (err) {
    ElMessage.error(err || '获取分类列表失败');
  } finally {
    loading.value = false;
  }
};

const handleAdd = () => {
  resetForm();
  dialogTitle.value = '新增分类';
  dialogVisible.value = true;
};

const handleEdit = (row) => {
  resetForm();
  isEdit.value = true;
  editId.value = row.id;
  form.name = row.name;
  form.code = row.code;
  form.sort_order = row.sort_order ?? 0;
  dialogTitle.value = '编辑分类';
  dialogVisible.value = true;
};

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该分类吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    });
    const res = await deleteCategory(row.id);
    if (res.code === 200) {
      ElMessage.success('删除成功');
      await fetchCategories();
    } else {
      ElMessage.error(res.message || '删除失败');
    }
  } catch (err) {
    if (err !== 'cancel') {
      ElMessage.error(err || '删除失败');
    }
  }
};

const submitForm = async () => {
  const valid = await formRef.value.validate().catch(() => false);
  if (!valid) return;

  submitting.value = true;
  try {
    const payload = {
      name: form.name,
      code: form.code,
      sort_order: form.sort_order,
    };
    const res = isEdit.value
      ? await updateCategory(editId.value, payload)
      : await createCategory(payload);
    if (res.code === 200) {
      ElMessage.success(isEdit.value ? '更新成功' : '创建成功');
      dialogVisible.value = false;
      await fetchCategories();
    } else {
      ElMessage.error(res.message || (isEdit.value ? '更新失败' : '创建失败'));
    }
  } catch (err) {
    ElMessage.error(err || (isEdit.value ? '更新失败' : '创建失败'));
  } finally {
    submitting.value = false;
  }
};

onMounted(() => {
  fetchCategories();
});
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
