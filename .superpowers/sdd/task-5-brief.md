# Task 5: Frontend Project Scaffold

**Goal:** Set up the Vue 3 frontend project with Element Plus, Pinia, Vue Router, Axios, and Vite.

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/vite.config.js`
- Create: `frontend/index.html`
- Create: `frontend/src/main.js`
- Create: `frontend/src/App.vue`
- Create: `frontend/src/router/index.js` (basic placeholder)

**Key Implementation Details:**

1. `package.json`:
   - Dependencies: `vue@^3.4.0`, `vue-router@^4.2.0`, `pinia@^2.1.0`, `element-plus@^2.5.0`, `axios@^1.6.0`
   - DevDependencies: `vite@^5.0.0`, `@vitejs/plugin-vue@^5.0.0`

2. `vite.config.js`:
   - Vue plugin
   - Dev server port 3000
   - Proxy `/api` to `http://localhost:8000`

3. `index.html`:
   - Standard HTML5 template
   - `<div id="app"></div>`
   - Script src `/src/main.js`

4. `src/main.js`:
   - Create Vue app
   - Use Pinia, Vue Router, Element Plus
   - Mount to `#app`

5. `src/App.vue`:
   - Simple root component with `<router-view />`

6. `src/router/index.js`:
   - Basic placeholder router with createWebHistory
   - One route for `/` that shows a simple hello message

**Verification:**
1. `cd frontend && npm install`
2. `npm run dev`
3. Expected: Vite dev server starts on port 3000, page loads without errors

**Commit:** `git add frontend/ && git commit -m "feat: frontend project scaffold with Vue 3, Element Plus, Pinia, Vite"`

**Full plan reference:** `docs/superpowers/plans/2026-08-03-corporate-announcement-system-m1.md` Task 5 section.
