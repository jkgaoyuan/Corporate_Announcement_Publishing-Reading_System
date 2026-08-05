import { describe, it, expect, vi, beforeEach } from 'vitest';
import { mount } from '@vue/test-utils';
import { setActivePinia, createPinia } from 'pinia';
import { nextTick } from 'vue';
import AnnouncementListView from '@/views/announcement/AnnouncementListView.vue';

vi.mock('@/api/announcement.js', () => ({
  getAnnouncements: vi.fn(),
}));

import { getAnnouncements } from '@/api/announcement.js';

describe('AnnouncementListView (TC-FE-011~014)', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    vi.clearAllMocks();
  });

  function mountComponent() {
    return mount(AnnouncementListView, {
      global: {
        stubs: {
          'el-card': true,
          'el-table': true,
          'el-table-column': true,
          'el-tag': true,
          'el-pagination': true,
          'el-button': true,
        },
      },
    });
  }

  it('fetches announcements on mount', async () => {
    getAnnouncements.mockResolvedValue({
      code: 200,
      data: { items: [], total: 0 },
    });
    mountComponent();
    await nextTick();
    expect(getAnnouncements).toHaveBeenCalledWith({ skip: 0, limit: 10, status: 'PUBLISHED' });
  });

  it('updates page and fetches on pagination change', async () => {
    getAnnouncements.mockResolvedValue({
      code: 200,
      data: { items: [], total: 20 },
    });
    const wrapper = mountComponent();
    await nextTick();
    wrapper.vm.handlePageChange(2);
    await nextTick();
    expect(getAnnouncements).toHaveBeenLastCalledWith({ skip: 10, limit: 10, status: 'PUBLISHED' });
    expect(wrapper.vm.page).toBe(2);
  });

  it('displays unknown priority as raw value in fallback logic', () => {
    const wrapper = mountComponent();
    expect(wrapper.vm.priorityLabel('UNKNOWN')).toBe('UNKNOWN');
    expect(wrapper.vm.priorityType('UNKNOWN')).toBe('info');
  });
});
