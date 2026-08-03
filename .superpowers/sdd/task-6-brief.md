# Task 6: Axios Interceptor + Auth Store + Login Page

**Goal:** Implement Axios request/response interceptors, Pinia auth store, Vue Router with navigation guards, and a login page.

**Files:**
- Create: `frontend/src/api/request.js`
- Create: `frontend/src/api/auth.js`
- Create: `frontend/src/store/auth.js`
- Modify: `frontend/src/router/index.js`
- Create: `frontend/src/views/login/LoginView.vue`

**Key Implementation Details:**

1. `frontend/src/api/request.js`:
   - Axios instance with baseURL `/api`, timeout 10000
   - Request interceptor: inject `Authorization: Bearer ${token}` from auth store
   - Response interceptor: unwrap `response.data`, handle 401 by clearing auth and redirecting to `/login`

2. `frontend/src/api/auth.js`:
   - `login(data)` → POST `/auth/login`
   - `getCurrentUser()` → GET `/users/me`

3. `frontend/src/store/auth.js`:
   - Pinia store with state: `token` (from localStorage), `user`
   - Actions: `login(credentials)`, `logout()`, `fetchUser()`
   - `login` saves token to localStorage
   - `logout` clears token and user

4. `frontend/src/router/index.js`:
   - Route `/login` → LoginView
   - Route `/` → redirect to `/announcements`
   - Navigation guard: redirect to `/login` if not authenticated (except `/login`)

5. `frontend/src/views/login/LoginView.vue`:
   - Element Plus form with username and password fields
   - Form validation: required, password min 6 chars
   - On submit: call `authStore.login()`, on success redirect to `/`
   - Simple styling with Element Plus components

**Verification:**
1. Start backend: `cd backend && uvicorn app.main:app --reload --port 8000`
2. Start frontend: `cd frontend && npm run dev`
3. Open `http://localhost:3000/login`
4. Enter admin/admin123, click login
5. Expected: Token saved to localStorage, redirected to `/announcements` (blank page OK for now)
6. Verify `GET /api/users/me` is called automatically after login (optional)

**Commit:** `git add frontend/ && git commit -m "feat: axios interceptor, auth store, login page with routing guards"`

**Full plan reference:** `docs/superpowers/plans/2026-08-03-corporate-announcement-system-m1.md` Task 6 section.
