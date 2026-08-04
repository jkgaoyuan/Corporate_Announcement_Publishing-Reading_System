<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <span>发布公告</span>
      </div>
    </template>

    <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
      <el-form-item label="标题" prop="title">
        <el-input v-model="form.title" placeholder="请输入公告标题" />
      </el-form-item>

      <el-form-item label="分类" prop="category_id">
        <el-select v-model="form.category_id" placeholder="请选择分类" style="width: 100%">
          <el-option
            v-for="cat in categories"
            :key="cat.id"
            :label="cat.name"
            :value="cat.id"
          />
        </el-select>
      </el-form-item>

      <el-form-item label="内容" prop="content">
        <RichTextEditor v-model="form.content" placeholder="请输入公告内容" />
      </el-form-item>

      <el-form-item label="优先级">
        <el-radio-group v-model="form.priority">
          <el-radio label="NORMAL">普通</el-radio>
          <el-radio label="URGENT">紧急</el-radio>
          <el-radio label="TOP">置顶</el-radio>
        </el-radio-group>
      </el-form-item>

      <el-form-item label="发布范围">
        <el-radio-group v-model="form.scope_type">
          <el-radio label="ALL">全员</el-radio>
          <el-radio label="DEPARTMENT">本部门</el-radio>
        </el-radio-group>
      </el-form-item>

      <el-form-item label="生效时间">
        <el-date-picker
          v-model="form.effective_date"
          type="datetime"
          placeholder="选择生效时间"
          style="width: 100%"
        />
      </el-form-item>

      <el-form-item label="过期时间">
        <el-date-picker
          v-model="form.expiry_date"
          type="datetime"
          placeholder="选择过期时间"
          style="width: 100%"
        />
      </el-form-item>

      <el-form-item label="允许评论">
        <el-switch v-model="form.is_comment_enabled" />
      </el-form-item>

      <el-form-item label="附件">
        <div class="file-input-wrap">
          <input
            type="file"
            multiple
            ref="fileInput"
            @change="handleFileChange"
            style="display: none"
          />
          <el-button @click="fileInput?.click()">选择文件</el-button>
          <div v-if="selectedFiles.length" class="file-list">
            <div v-for="(file, idx) in selectedFiles" :key="idx" class="file-item">
              <span>{{ file.name }} ({{ formatSize(file.size) }})</span>
              <el-button link type="danger" @click="removeFile(idx)">删除</el-button>
            </div>
          </div>
        </div>
      </el-form-item>

      <el-form-item>
        <el-button type="primary" @click="submitForm" :loading="submitting">提交</el-button>
        <el-button @click="router.back()">取消</el-button>
      </el-form-item>
    </el-form>
  </el-card>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import { createAnnouncement } from '@/api/announcement.js';
import { getCategories } from '@/api/category.js';
import { uploadAttachment } from '@/api/attachment.js';
import RichTextEditor from '@/components/RichTextEditor.vue';

const router = useRouter();
const formRef = ref(null);
const fileInput = ref(null);
const submitting = ref(false);
const categories = ref([]);
const selectedFiles = ref([]);

const form = reactive({
  title: '',
  category_id: null,
  content: '',
  priority: 'NORMAL',
  scope_type: 'ALL',
  effective_date: null,
  expiry_date: null,
  is_comment_enabled: true,
});

const rules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  category_id: [{ required: true, message: '请选择分类', trigger: 'change' }],
  content: [{ required: true, message: '请输入内容', trigger: 'change' }],
};

const handleFileChange = (e) => {
  const files = Array.from(e.target.files || []);
  selectedFiles.value.push(...files);
  e.target.value = '';
};

const removeFile = (idx) => {
  selectedFiles.value.splice(idx, 1);
};

const formatSize = (size) => {
  if (size < 1024) return size + ' B';
  if (size < 1024 * 1024) return (size / 1024).toFixed(1) + ' KB';
  return (size / (1024 * 1024)).toFixed(1) + ' MB';
};

const fetchCategories = async () => {
  try {
    const res = await getCategories();
    if (res.code === 200) {
      categories.value = res.data || [];
    } else {
      ElMessage.error(res.message || '获取分类失败');
    }
  } catch (err) {
    ElMessage.error(err || '获取分类失败');
  }
};

const submitForm = async () => {
  const valid = await formRef.value.validate().catch(() => false);
  if (!valid) return;

  submitting.value = true;
  try {
    const payload = {
      title: form.title,
      category_id: form.category_id,
      content: form.content,
      priority: form.priority,
      scope_type: form.scope_type,
      is_comment_enabled: form.is_comment_enabled,
    };
    if (form.effective_date) {
      payload.effective_date = new Date(form.effective_date).toISOString();
    }
    if (form.expiry_date) {
      payload.expiry_date = new Date(form.expiry_date).toISOString();
    }

    const res = await createAnnouncement(payload);
    if (res.code === 200) {
      const annId = res.data.id;
      // Upload attachments if any
      if (selectedFiles.value.length > 0) {
        for (const file of selectedFiles.value) {
          try {
            await uploadAttachment(annId, file);
          } catch (err) {
            ElMessage.warning(`${file.name} 上传失败`);
          }
        }
      }
      ElMessage.success('发布成功');
      router.push('/announcements');
    } else {
      ElMessage.error(res.message || '发布失败');
    }
  } catch (err) {
    ElMessage.error(err || '发布失败');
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
.file-input-wrap {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.file-list {
  margin-top: 8px;
}
.file-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 4px 8px;
  background: #f5f7fa;
  border-radius: 4px;
  margin-bottom: 4px;
  font-size: 13px;
}
</style>
