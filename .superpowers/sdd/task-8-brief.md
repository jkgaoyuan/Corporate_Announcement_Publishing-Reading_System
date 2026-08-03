# Task 8: Announcement Category Frontend

**Goal:** Implement the category management frontend page with table, form dialog, and CRUD operations.

**Files:**
- Create: `frontend/src/api/category.js`
- Create: `frontend/src/views/category/CategoryListView.vue`
- Modify: `frontend/src/router/index.js`

**Key Implementation Details:**

1. `frontend/src/api/category.js`:
```javascript
import request from './request.js';
export const getCategories = () => request.get('/categories');
export const createCategory = (data) => request.post('/categories', data);
export const updateCategory = (id, data) => request.put(`/categories/${id}`, data);
export const deleteCategory = (id) => request.delete(`/categories/${id}`);
```

2. `frontend/src/views/category/CategoryListView.vue`:
   - `el-card` with `el-table` showing categories (columns: name, code, sort_order, status, actions)
   - Actions: Edit button (opens `el-dialog` with form), Delete button (confirm with `ElMessageBox`)
   - Top-right: "新增分类" button
   - Form fields: name, code, sort_order
   - Form validation: name required, code required, sort_order number
   - On mount: load categories
   - After create/update/delete: refresh table

3. `frontend/src/router/index.js`:
   - Add `{ path: '/categories', component: () => import('@/views/category/CategoryListView.vue') }`

**Verification:**
1. Start backend and frontend
2. Navigate to `http://localhost:3000/categories`
3. Add a new category, edit it, delete it
4. Expected: Table refreshes after each operation

**Commit:** `git add frontend/src/ && git commit -m "feat: announcement category management frontend"`

**Full plan reference:** `docs/superpowers/plans/2026-08-03-corporate-announcement-system-m1.md` Task 8 section.
