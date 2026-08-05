<template>
  <div class="announcement-form-page">
    <!-- 顶部固定操作栏 -->
    <div class="sticky-header">
      <div class="header-inner">
        <span class="header-title">📝 发布公告</span>
        <div class="header-actions">
          <el-button size="large" @click="router.back()">取消</el-button>
          <el-button size="large" type="primary" @click="submitForm" :loading="submitting">
            发布
          </el-button>
        </div>
      </div>
    </div>

    <!-- 主体内容 -->
    <div class="form-body">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="0">
        <!-- 编辑区卡片 -->
        <div class="editor-section">
          <el-form-item prop="title" class="title-form-item">
            <input
              v-model="form.title"
              type="text"
              class="blog-title-input"
              placeholder="请输入公告标题"
              maxlength="256"
            />
            <div class="title-border" />
          </el-form-item>

          <el-form-item prop="content" class="content-form-item">
            <RichTextEditor v-model="form.content" placeholder="请输入公告内容..." />
          </el-form-item>
        </div>

        <!-- 设置面板 -->
        <el-card class="settings-panel" shadow="never">
          <template #header>
            <div class="settings-header">
              <span>⚙️ 更多设置</span>
            </div>
          </template>

          <el-row :gutter="20">
            <el-col :xs="24" :sm="12">
              <el-form-item label="分类" prop="category_id" label-width="80px">
                <el-select v-model="form.category_id" placeholder="请选择分类" style="width: 100%">
                  <el-option
                    v-for="cat in categories"
                    :key="cat.id"
                    :label="cat.name"
                    :value="cat.id"
                  />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12">
              <el-form-item label="优先级" label-width="80px">
                <el-radio-group v-model="form.priority">
                  <el-radio label="NORMAL">普通</el-radio>
                  <el-radio label="URGENT">紧急</el-radio>
                  <el-radio label="TOP">置顶</el-radio>
                </el-radio-group>
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="20">
            <el-col :xs="24" :sm="12">
              <el-form-item label="生效时间" label-width="80px">
                <el-date-picker
                  v-model="form.effective_date"
                  type="datetime"
                  placeholder="选择生效时间"
                  style="width: 100%"
                />
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12">
              <el-form-item label="过期时间" label-width="80px">
                <el-date-picker
                  v-model="form.expiry_date"
                  type="datetime"
                  placeholder="选择过期时间"
                  style="width: 100%"
                />
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="20">
            <el-col :xs="24" :sm="12">
              <el-form-item label="发布范围" label-width="80px">
                <el-radio-group v-model="form.scope_type">
                  <el-radio label="ALL">全员</el-radio>
                  <el-radio label="DEPARTMENT">指定部门</el-radio>
                </el-radio-group>
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12">
              <el-form-item label="允许评论" label-width="80px">
                <el-switch v-model="form.is_comment_enabled" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-row v-if="form.scope_type === 'DEPARTMENT'" :gutter="20">
            <el-col :span="24">
              <el-form-item label="选择部门" label-width="80px">
                <el-select
                  v-model="form.department_ids"
                  multiple
                  placeholder="请选择推送部门"
                  style="width: 100%"
                >
                  <el-option
                    v-for="dept in departments"
                    :key="dept.id"
                    :label="dept.name"
                    :value="dept.id"
                  />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>

          <el-form-item label="封面图" label-width="80px">
            <div class="file-input-wrap">
              <input
                type="file"
                accept="image/*"
                ref="coverInput"
                @change="handleCoverChange"
                style="display: none"
              />
              <el-button @click="coverInput?.click()" size="small">
                🖼️ 选择图片
              </el-button>
              <div v-if="selectedCoverImage" class="cover-preview">
                <img :src="coverPreviewUrl" class="cover-img" />
                <el-button link type="danger" size="small" @click="removeCover">删除</el-button>
              </div>
            </div>
          </el-form-item>

          <el-form-item label="附件" label-width="80px">
            <div class="file-input-wrap">
              <input
                type="file"
                multiple
                ref="fileInput"
                @change="handleFileChange"
                style="display: none"
              />
              <el-button @click="fileInput?.click()" size="small">
                📎 选择文件
              </el-button>
              <div v-if="selectedFiles.length" class="file-list">
                <div v-for="(file, idx) in selectedFiles" :key="idx" class="file-item">
                  <span>{{ file.name }} ({{ formatSize(file.size) }})</span>
                  <el-button link type="danger" size="small" @click="removeFile(idx)">删除</el-button>
                </div>
              </div>
            </div>
          </el-form-item>
        </el-card>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import { createAnnouncement, updateAnnouncement } from '@/api/announcement.js';
import { getCategories } from '@/api/category.js';
import { getDepartments } from '@/api/department.js';
import { uploadAttachment } from '@/api/attachment.js';
import RichTextEditor from '@/components/RichTextEditor.vue';

const router = useRouter();
const formRef = ref(null);
const fileInput = ref(null);
const coverInput = ref(null);
const submitting = ref(false);
const categories = ref([]);
const departments = ref([]);
const selectedFiles = ref([]);
const selectedCoverImage = ref(null);
const coverPreviewUrl = ref('');

const form = reactive({
  title: '',
  category_id: null,
  content: '',
  priority: 'NORMAL',
  scope_type: 'ALL',
  department_ids: [],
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

const handleCoverChange = (e) => {
  const file = e.target.files?.[0];
  if (!file) return;
  selectedCoverImage.value = file;
  coverPreviewUrl.value = URL.createObjectURL(file);
  e.target.value = '';
};

const removeCover = () => {
  selectedCoverImage.value = null;
  coverPreviewUrl.value = '';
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

const fetchDepartments = async () => {
  try {
    const res = await getDepartments();
    if (res.code === 200) {
      departments.value = res.data || [];
    }
  } catch {
    // ignore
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
    if (form.scope_type === 'DEPARTMENT' && form.department_ids.length > 0) {
      payload.department_ids = form.department_ids;
    }

    const res = await createAnnouncement(payload);
    if (res.code === 200) {
      const annId = res.data.id;
      if (selectedCoverImage.value) {
        try {
          const upRes = await uploadAttachment(annId, selectedCoverImage.value);
          if (upRes.code === 200 && upRes.data?.file_path) {
            await updateAnnouncement(annId, { cover_image: upRes.data.file_path });
          }
        } catch (err) {
          ElMessage.warning('封面图上传失败');
        }
      }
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
  fetchDepartments();
});
</script>

<style scoped>
.announcement-form-page {
  background: #f5f7fa;
  min-height: 100vh;
}

/* 顶部固定栏 */
.sticky-header {
  position: sticky;
  top: 0;
  z-index: 200;
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  padding: 12px 24px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}
.header-inner {
  max-width: 900px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.header-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}
.header-actions {
  display: flex;
  gap: 12px;
}

/* 主体区域 */
.form-body {
  max-width: 900px;
  margin: 0 auto;
  padding: 24px;
}

/* 编辑区 */
.editor-section {
  background: #fff;
  border-radius: 8px;
  padding: 40px 48px 64px;
  margin-bottom: 16px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

/* 标题输入 */
.title-form-item {
  margin-bottom: 24px;
}
.title-form-item :deep(.el-form-item__content),
.content-form-item :deep(.el-form-item__content) {
  display: block;
  width: 100%;
}.blog-title-input {
  width: 100%;
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  border: none;
  outline: none;
  padding: 8px 0;
  background: transparent;
  line-height: 1.4;
}
.blog-title-input::placeholder {
  color: #c0c4cc;
  font-weight: 400;
}
.title-border {
  height: 1px;
  background: #e4e7ed;
  margin-top: 8px;
  transition: background 0.3s;
}
.blog-title-input:focus + .title-border {
  background: #409eff;
}

/* 内容编辑器 */
.content-form-item {
  margin-bottom: 0;
}

/* 设置面板 */
.settings-panel {
  border-radius: 8px;
}
.settings-header {
  display: flex;
  align-items: center;
  gap: 6px;
  font-weight: 600;
  color: #303133;
}

/* 附件列表 */
.file-input-wrap {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.file-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.file-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 12px;
  background: #f5f7fa;
  border-radius: 4px;
  font-size: 13px;
  color: #606266;
}

.cover-preview {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 8px;
}
.cover-img {
  width: 120px;
  height: 80px;
  object-fit: cover;
  border-radius: 4px;
  border: 1px solid #e4e7ed;
}

/* 响应式 */
@media (max-width: 768px) {
  .editor-section {
    padding: 24px;
  }
  .blog-title-input {
    font-size: 22px;
  }
  .form-body {
    padding: 16px;
  }
}
</style>
