# Corporate Announcement Publishing & Reading System

企业公告发布与阅读系统 —— 支持公告全生命周期管理、阅读统计、审计日志与自动化运维的后台管理系统。

---

## 📋 项目概览

本项目为企业内部公告发布与阅读的一站式解决方案，覆盖公告创建、审批、发布、阅读、归档的完整流程，并提供数据统计与操作审计能力，助力企业信息高效、安全、合规地流转。

### 核心功能模块

| 模块 | 功能说明 |
|------|----------|
| **公告管理** | 公告的创建、编辑、发布、置顶、归档、搜索、分类管理、发布时间范围筛选、指定部门多选推送 |
| **附件管理** | 支持多附件上传与下载，单文件最大 10MB；公告支持封面图上传 |
| **评论互动** | 员工可对公告发表评论与点赞，支持富文本编辑器；归档后自动关闭评论 |
| **阅读统计** | 实时追踪公告阅读人数与阅读率，支持 Excel / CSV 导出；管理员可查看未读人员名单并一键催读 |
| **审计日志** | 全量记录用户操作行为，支持按时间/用户/操作类型查询 |
| **自动归档** | APScheduler 定时任务，每日凌晨自动归档过期公告 |
| **权限控制** | 基于角色的访问控制（RBAC），前端菜单按角色动态显示，区分系统管理员、部门管理员与普通员工 |
| **未读提醒** | 登录后自动弹窗提示未读公告，60 秒轮询实时通知 |

---

## 🏗️ 技术架构

### 后端技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.10+ | 编程语言 |
| FastAPI | 0.110.0 | Web 框架 |
| SQLAlchemy | 2.0.28 | ORM（异步支持） |
| Alembic | 1.13.1 | 数据库迁移 |
| PostgreSQL | 15 | 关系型数据库 |
| asyncpg | 0.29.0 | 异步 PostgreSQL 驱动 |
| Redis | 7 | 缓存与会话存储 |
| APScheduler | 3.10.4 | 定时任务调度 |
| python-jose | 3.3.0 | JWT 认证 |
| passlib + bcrypt | 4.0.1 | 密码哈希 |
| openpyxl | 3.1.2 | Excel 导出 |
| pytest | 8.1.1 | 单元测试 |

### 前端技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Vue | 3.4.0 | 前端框架 |
| Vite | 5.0.0 | 构建工具 |
| Element Plus | 2.5.0 | UI 组件库 |
| Pinia | 2.1.0 | 状态管理 |
| Vue Router | 4.2.0 | 路由管理 |
| Axios | 1.6.0 | HTTP 客户端 |
| ECharts | 5.5.0 | 数据可视化 |
| Quill | 2.0.3 | 富文本编辑器 |
| vitest | 1.6.0 | 单元测试 |

### 部署架构

- **Docker** + **Docker Compose** 一键编排
- **Nginx** 反向代理与静态资源服务
- 内置大陆镜像源替换，确保无外部依赖即可构建

---

## 🚀 快速开始

### 前置要求

- Docker & Docker Compose
- Git

### 1. 克隆仓库

```bash
git clone https://github.com/jkgaoyuan/Corporate_Announcement_Publishing-Reading_System.git
cd Corporate_Announcement_Publishing-Reading_System
```

### 2. 启动服务

```bash
cd docker
docker-compose up -d
```

服务启动后访问：

| 服务 | 地址 | 说明 |
|------|------|------|
| 前端页面 | http://localhost | 企业公告系统 Web 界面 |
| 后端 API | http://localhost:8000 | FastAPI 自动生成的 API 文档：/docs |
| 数据库 | localhost:5432 (容器内) | PostgreSQL，账号见 docker-compose.yml |

### 3. 初始化数据库

```bash
# 进入 backend 容器执行迁移
docker exec -it <backend-container-id> bash
alembic upgrade head
```

---

## 🛠️ 本地开发

### 后端开发

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 配置数据库连接等信息

# 运行迁移
alembic upgrade head

# 启动服务
uvicorn app.main:app --reload --port 8000

# 运行测试
pytest
```

### 前端开发

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 运行测试
npm run test

# 构建生产包
npm run build
```

---

## 📁 项目结构

```
.
├── backend/                    # FastAPI 后端
│   ├── app/
│   │   ├── api/v1/            # API 路由（公告、附件、评论、统计、审计等）
│   │   ├── core/              # 配置、数据库连接、安全工具
│   │   ├── crud/              # 数据访问层
│   │   ├── models/            # SQLAlchemy 数据模型
│   │   ├── schemas/           # Pydantic 数据校验模型
│   │   ├── services/          # 业务逻辑层
│   │   ├── middleware/        # 审计日志中间件
│   │   └── jobs/              # 定时任务（自动归档）
│   ├── alembic/               # 数据库迁移脚本
│   ├── tests/                 # pytest 测试套件（88+ 用例）
│   └── requirements.txt
├── frontend/                   # Vue 3 前端
│   ├── src/
│   │   ├── api/               # API 请求封装
│   │   ├── views/             # 页面视图（公告、分类、统计、审计等）
│   │   ├── components/        # 公共组件（富文本编辑器）
│   │   ├── router/            # 路由配置
│   │   └── store/             # Pinia 状态管理
│   ├── tests/                 # vitest 测试套件
│   └── package.json
├── docker/                     # Docker 配置
│   ├── docker-compose.yml
│   ├── Dockerfile-backend
│   ├── Dockerfile-frontend
│   └── nginx.conf
├── docs/                       # 开发文档与计划
├── .claude/                    # Claude 开发进度归档
└── CLAUDE.md                   # 开发协议与滚动待办池
```

---

## ✅ 测试

### 后端测试

```bash
cd backend
pytest -v
```

**覆盖模块**：认证、公告、分类、阅读记录、附件、评论、审计日志、统计导出、安全测试、端到端测试等 **88+ 用例**。

### 前端测试

```bash
cd frontend
npm run test
```

**覆盖模块**：API 请求、认证状态、路由守卫、组件渲染等。

---

## 📊 开发进度

| 里程碑 | 状态 | 主要交付 |
|--------|------|----------|
| **M1** | ✅ 完成 | 公告 CRUD、用户认证、阅读记录、分类管理、前后端测试套件 |
| **M2** | ✅ 完成 | 富文本编辑器、附件上传下载、评论系统、Docker Compose 部署 |
| **M3** | ✅ 完成 | 统计报表看板、Excel 导出、审计日志、自动归档、安全/性能基线测试 |

详细开发日志与决策记录见 `.claude/sessions/` 目录。

---

## 🔐 安全特性

- JWT Bearer Token 认证，Access Token 24 小时有效期
- bcrypt 密码哈希存储
- CORS 跨域控制
- 文件上传类型与大小限制
- SQL 注入防护（ORM 参数化查询）
- 全量操作审计日志

---

## 📄 许可证

MIT License

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request。开发前请阅读：

- `CLAUDE.md` — 开发协议与归档规范
- `testing-guidelines.md` — 测试设计方法
- `ARCHITECTURE.md` — 系统架构说明
