<template>
  <div ref="editorContainer" class="rich-text-editor" />
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue';
import Quill from 'quill';
import 'quill/dist/quill.snow.css';

const props = defineProps({
  modelValue: { type: String, default: '' },
  placeholder: { type: String, default: '请输入内容...' },
});

const emit = defineEmits(['update:modelValue']);

const editorContainer = ref(null);
let quill = null;

onMounted(() => {
  quill = new Quill(editorContainer.value, {
    theme: 'snow',
    placeholder: props.placeholder,
    modules: {
      toolbar: [
        [{ header: [1, 2, 3, false] }],
        ['bold', 'italic', 'underline', 'strike'],
        [{ color: [] }, { background: [] }],
        [{ list: 'ordered' }, { list: 'bullet' }],
        [{ align: [] }],
        ['link', 'image'],
        ['clean'],
      ],
    },
  });

  if (props.modelValue) {
    quill.root.innerHTML = props.modelValue;
  }

  quill.on('text-change', () => {
    emit('update:modelValue', quill.root.innerHTML);
  });
});

watch(
  () => props.modelValue,
  (val) => {
    if (quill && val !== quill.root.innerHTML) {
      quill.root.innerHTML = val;
    }
  }
);

onBeforeUnmount(() => {
  if (quill) {
    quill = null;
  }
});
</script>

<style scoped>
.rich-text-editor {
  width: 100%;
  box-sizing: border-box;
}
.rich-text-editor :deep(.ql-toolbar) {
  border-radius: 4px 4px 0 0;
  border-color: #dcdfe6;
  background: #f5f7fa;
  box-sizing: border-box;
}
.rich-text-editor :deep(.ql-container) {
  min-height: 400px;
  border-radius: 0 0 4px 4px;
  border-color: #dcdfe6;
  background: #fff;
  box-sizing: border-box;
}
.rich-text-editor :deep(.ql-editor) {
  min-height: 400px;
  font-size: 14px;
  line-height: 1.8;
  padding: 12px 15px;
}
.rich-text-editor :deep(.ql-editor.ql-blank::before) {
  font-style: normal;
  color: #a8abb2;
}
</style>
