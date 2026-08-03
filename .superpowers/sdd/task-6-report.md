# Task 6 完成报告

## 完成内容

1. **Axios 请求封装** (`frontend/src/api/request.js`)
   - 创建了 axios 实例，配置 `baseURL: '/api'`，`timeout: 10000`
   - 请求拦截器自动注入 `Authorization: Bearer <token>`
   - 响应拦截器返回 `response.data`，并在 401 时自动登出、跳转 `/login`

2. **Auth API 模块** (`frontend/src/api/auth.js`)
   - 封装 `login` 和 `getCurrentUser` 接口

3. **Pinia Auth Store** (`frontend/src/store/auth.js`)
   - `token` 持久化到 `localStorage`
   - `login()` 调用 API 并保存 token
   - `fetchUser()` 获取当前用户信息
   - `logout()` 清除 token 和用户信息

4. **登录页面** (`frontend/src/views/login/LoginView.vue`)
   - Element Plus 表单，包含用户名、密码输入
   - 表单校验：必填、密码至少 6 位
   - 登录成功后跳转到 `/`
   - 居中卡片布局

5. **路由守卫** (`frontend/src/router/index.js`)
   - 新增 `/login` 路由
   - `beforeEach` 导航守卫：未登录用户访问非登录页时重定向到 `/login`

6. **Vite 路径别名** (`frontend/vite.config.js`)
   - 添加 `@` -> `src` 的 resolve alias，确保 `@/store/auth.js` 等路径正确解析

## 验证结果

- `npm run build`（通过 `npx vite build`）成功构建，无报错
- 后端 `uvicorn` 启动后，`POST /api/auth/login` 和 `GET /api/users/me` 均正常响应
- 前端 dev server (`vite --port 3000`) 启动后，`/api` 代理到 `localhost:8000` 正常
- 登录页可正常访问，API 链路通畅

## 遇到的问题

- **路径中的 `&` 符号导致 Windows shell 解析问题**：项目路径包含 `Corporate_Announcement_Publishing&Reading_System`，`npm` 调用 `cmd.exe` 时会将 `&` 解释为命令分隔符。解决方式：绕过 `npm scripts`，直接调用 `./node_modules/.bin/vite build`（Git Bash 脚本）。
- **Vite 无法解析 `@/` 别名**：初始构建报错 `Rollup failed to resolve import "@/store/auth.js"`。解决方式：在 `vite.config.js` 中添加 `resolve.alias: { '@': path.resolve(__dirname, 'src') }`。

## 提交

Commit: `ade2088` — `feat: axios interceptor, auth store, login page with routing guards`
