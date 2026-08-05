import { describe, it, expect, vi, beforeEach } from 'vitest';
import { mount } from '@vue/test-utils';
import { setActivePinia, createPinia } from 'pinia';
import AnnouncementDetailView from '@/views/announcement/AnnouncementDetailView.vue';

vi.mock('@/api/announcement.js', () => ({
  getAnnouncement: vi.fn().mockResolvedValue({
    code: 200,
    data: {
      id: 1,
      title: 'Test',
      content: '<p>Hello</p>',
      publisher_real_name: 'Admin',
      created_at: '2024-01-01',
      view_count: 5,
      attachments: [
        { id: 10, original_filename: 'doc.pdf', file_size: 2048, mime_type: 'application/pdf' },
        { id: 11, original_filename: 'img.png', file_size: 1024, mime_type: 'image/png' },
      ],
    },
  }),
}));

vi.mock('@/api/readRecord.js', () => ({
  markAsRead: vi.fn().mockResolvedValue({}),
}));

const mockPush = vi.fn();
vi.mock('vue-router', () => ({
  useRoute: () => ({ params: { id: '1' } }),
  useRouter: () => ({ back: vi.fn(), push: mockPush }),
}));

describe('AnnouncementDetailView attachments', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
  });

  it('renders attachment list when announcement has attachments', async () => {
    const wrapper = mount(AnnouncementDetailView);
    await new Promise((r) => setTimeout(r, 50));
    await wrapper.vm.$nextTick();

    const links = wrapper.findAll('.attachments a');
    expect(links.length).toBe(2);
    expect(links[0].text()).toBe('doc.pdf');
    expect(links[1].text()).toBe('img.png');
  });

  it('hides attachment section when no attachments', async () => {
    const { getAnnouncement } = await import('@/api/announcement.js');
    getAnnouncement.mockResolvedValueOnce({
      code: 200,
      data: {
        id: 2,
        title: 'No Attachments',
        content: '',
        publisher_real_name: 'Admin',
        created_at: '2024-01-01',
        view_count: 1,
        attachments: [],
      },
    });

    const wrapper = mount(AnnouncementDetailView);
    await new Promise((r) => setTimeout(r, 50));
    await wrapper.vm.$nextTick();

    expect(wrapper.find('.attachments').exists()).toBe(false);
  });

  it('formats file size correctly', async () => {
    const wrapper = mount(AnnouncementDetailView);
    await new Promise((r) => setTimeout(r, 50));
    await wrapper.vm.$nextTick();

    const sizes = wrapper.findAll('.file-size');
    expect(sizes[0].text()).toBe('(2.0 KB)');
    expect(sizes[1].text()).toBe('(1.0 KB)');
  });
});
