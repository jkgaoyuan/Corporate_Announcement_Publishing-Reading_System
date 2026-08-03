# Task 11: Announcement Form & List & Detail Frontend

**Goal:** Implement announcement list, detail, and create form pages.

**Files:**
- Create: `frontend/src/api/announcement.js`
- Create: `frontend/src/views/announcement/AnnouncementListView.vue`
- Create: `frontend/src/views/announcement/AnnouncementDetailView.vue`
- Create: `frontend/src/views/announcement/AnnouncementFormView.vue`
- Modify: `frontend/src/router/index.js`
- Modify: `frontend/src/App.vue` (add simple nav menu)

**Key Implementation Details:**

1. `frontend/src/api/announcement.js`:
```javascript
import request from './request.js';
export const getAnnouncements = (params) => request.get('/announcements', { params });
export const getAnnouncement = (id) => request.get(`/announcements/${id}`);
export const createAnnouncement = (data) => request.post('/announcements', data);
```

2. `frontend/src/views/announcement/AnnouncementListView.vue`:
   - `el-card` with `el-table`
   - Columns: title, category_name, publisher_real_name, priority (with el-tag), created_at, action
   - Priority tags: NORMAL=info, URGENT=danger, TOP=warning
   - Action: "查看" button linking to detail
   - Bottom: `el-pagination`
   - Load data with pagination: `skip: (page - 1) * 10, limit: 10`

3. `frontend/src/views/announcement/AnnouncementDetailView.vue`:
   - `el-card` with title, meta info (publisher, time, view_count), content
   - Back button
   - On mount: fetch announcement by route.params.id
   - After loading: auto-call markAsRead API (if read record API available)

4. `frontend/src/views/announcement/AnnouncementFormView.vue`:
   - `el-form` with fields:
     - title (el-input, required)
     - category_id (el-select, options loaded from getCategories API)
     - content (el-input type="textarea")
     - priority (el-radio-group: NORMAL, URGENT, TOP)
     - scope_type (el-radio-group: ALL, DEPARTMENT)
     - effective_date, expiry_date (el-date-picker)
     - is_comment_enabled (el-switch)
   - On submit: call createAnnouncement, then router.push('/announcements')

5. `frontend/src/router/index.js`:
   - Add routes:
     - `/announcements` → AnnouncementListView
     - `/announcements/:id` → AnnouncementDetailView
     - `/announcements/create` → AnnouncementFormView

6. `frontend/src/App.vue`:
   - Add a simple sidebar or top nav with links:
     - 公告列表 → /announcements
     - 发布公告 → /announcements/create
     - 分类管理 → /categories
   - Use Element Plus `el-menu` or simple nav links

**Verification:**
1. Start backend and frontend
2. Login, navigate to /announcements
3. Create an announcement via /announcements/create
4. View list, click detail
5. Expected: All pages work, data persists

**Commit:** `git add frontend/src/ && git commit -m "feat: announcement list, detail, and create form frontend"`

**Full plan reference:** `docs/superpowers/plans/2026-08-03-corporate-announcement-system-m1.md` Task 11 section.
