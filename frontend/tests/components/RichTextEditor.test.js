import { describe, it, expect, vi } from 'vitest';
import { mount } from '@vue/test-utils';
import { nextTick } from 'vue';

// Mock Quill before importing component
vi.mock('quill', () => {
  return {
    default: vi.fn().mockImplementation(function (container, options) {
      this.container = container;
      this.options = options;
      this.root = { innerHTML: '' };
      this.events = {};
      this.on = vi.fn((event, handler) => {
        this.events[event] = handler;
      });
      // simulate text-change when root.innerHTML is updated
      const originalSet = Object.getOwnPropertyDescriptor(this.root, 'innerHTML');
      Object.defineProperty(this.root, 'innerHTML', {
        get: () => this._html || '',
        set: (val) => {
          this._html = val;
          if (this.events['text-change']) {
            this.events['text-change']();
          }
        },
        configurable: true,
      });
    }),
  };
});

import RichTextEditor from '@/components/RichTextEditor.vue';

describe('RichTextEditor', () => {
  it('renders editor container', () => {
    const wrapper = mount(RichTextEditor);
    expect(wrapper.find('.rich-text-editor').exists()).toBe(true);
  });

  it('initializes Quill with correct options', async () => {
    const { default: Quill } = await import('quill');
    mount(RichTextEditor, { props: { modelValue: '', placeholder: 'Test placeholder' } });
    const lastCall = Quill.mock.calls[Quill.mock.calls.length - 1];
    expect(lastCall[1].theme).toBe('snow');
    expect(lastCall[1].placeholder).toBe('Test placeholder');
    expect(lastCall[1].modules.toolbar).toBeDefined();
  });

  it('emits update:modelValue on text change', async () => {
    const wrapper = mount(RichTextEditor, { props: { modelValue: '' } });
    await nextTick();
    const quillInstance = wrapper.vm.quill || wrapper.vm.__quill;
    // trigger via mock
    const { default: Quill } = await import('quill');
    const instance = Quill.mock.results[Quill.mock.results.length - 1].value;
    instance.root.innerHTML = '<p>Hello</p>';
    await nextTick();
    expect(wrapper.emitted('update:modelValue')).toBeTruthy();
    expect(wrapper.emitted('update:modelValue')[0]).toEqual(['<p>Hello</p>']);
  });

  it('syncs modelValue prop to Quill root.innerHTML', async () => {
    const wrapper = mount(RichTextEditor, { props: { modelValue: '<p>Initial</p>' } });
    await nextTick();
    const { default: Quill } = await import('quill');
    const instance = Quill.mock.results[Quill.mock.results.length - 1].value;
    expect(instance.root.innerHTML).toBe('<p>Initial</p>');

    await wrapper.setProps({ modelValue: '<p>Updated</p>' });
    await nextTick();
    expect(instance.root.innerHTML).toBe('<p>Updated</p>');
  });
});
