# PROJECT_DOCS - 公司公告系统项目总览

## 1. 技术选型

### 1.1 方案对比

#### 前端

| 维度 | Vue 3 + Element Plus | React + Ant Design |
|------|---------------------|-------------------|
| 学习曲线 | 低，中文文档完善 | 中等 |
| 企业后台生态 | 丰富，组件齐全 | 丰富 |
| 团队招聘 | 国内 Vue 开发者更多 | 一线更普遍 |
| 性能 | 优秀 | 优秀 |
| **结论** | **推荐** | 备选 |

#### 后端

| 维度 | FastAPI + SQLAlchemy (标准版) | NestJS + TypeScript (轻量版) |
|------|-------------------------------|------------------------------|
| RBAC 生态 | OAuth2 + JWT 自研或 fastapi-users | 需自研或引入第三方 |
| 审计/中间件 | Middleware / BackgroundTasks 原生支持 | 有 but 生态较新 |
| 并发处理 | 原生异步 (async/await)，性能优越 | 单线程 + 异步 |
| 维护人员 | Python 人才充足，AI/数据领域热门 | Node.js 相对少 |
| 开发速度 | 快（自动 API 文档 + Pydantic 校验） | 快 |
| **结论** | **推荐（企业场景）** | 推荐（快速验证） |

#### 数据库

| 维度 | PostgreSQL (标准版) | SQLite (轻量版) |
|------|---------------------|-----------------|
| 并发能力 | 强 | 弱（写锁） |
| 事务支持 | 完善 | 完善 |
| JSON 字段 | 原生支持 | 需转换 |
| 扩展性 | 高 | 低 |
| 运维 | 需独立部署 | 零配置 |
| **结论** | **推荐（生产）** | 仅开发/演示 |

### 1.2 最终选型

| 层级 | 技术 | 版本 |
|------|------|------|
| 前端框架 | Vue | 3.4+ |
| UI 组件库 | Element Plus | 2.5+ |
| 状态管理 | Pinia | 2.1+ |
| 后端框架 | FastAPI | 0.110+ |
| 安全框架 | OAuth2PasswordBearer + python-jose | 3.3+ |
| 数据访问 | SQLAlchemy 2.0 (async) | 2.0+ |
| 数据库 | PostgreSQL | 15+ |
| 缓存 | Redis | 7+ |
| 构建工具 | pip + requirements.txt | - |
| 部署 | Docker Compose | 2.20+ |

## 2. 架构图描述

### 2.1 部署架构

```
┌─────────────────────────────────────────────┐
│                 用户浏览器                    │
└──────────────────────┬──────────────────────┘
                       │ HTTPS
┌──────────────────────▼──────────────────────┐
│  Nginx (前端静态资源 + 反向代理)              │
│  - 前端 SPA (Vue 3 打包产物)                 │
│  - /api/* 转发至后端                         │
└──────────────────────┬──────────────────────┘
                       │
┌──────────────────────▼──────────────────────┐
│  FastAPI 应用容器 (Uvicorn)                   │
│  - Router (REST API)                         │
│  - Service (业务逻辑)                        │
│  - SQLAlchemy ORM (数据访问)                  │
└──────────┬─────────────────────┬────────────┘
           │                     │
┌──────────▼──────────┐ ┌───────▼────────┐
│  PostgreSQL 容器     │ │  Redis 容器     │
│  - 业务数据          │ │  - 会话缓存      │
│  - 审计日志          │ │  - 未读计数缓存  │
└─────────────────────┘ └────────────────┘
```

### 2.2 运行时架构

```
请求流程：Browser → Nginx → FastAPI (Uvicorn) → Service → SQLAlchemy → PostgreSQL

安全拦截：JWT Middleware → OAuth2 Authentication → Depends 权限校验 → API Router

定时任务：APScheduler → Archive Job / Backup Job
```

## 3. 目录结构

```
corporate-announcement-system/
├── frontend/                          # 前端项目
│   ├── public/
│   ├── src/
│   │   ├── api/                       # Axios 封装 + API 接口
│   │   ├── assets/
│   │   ├── components/                # 公共组件
│   │   ├── views/                     # 页面视图
│   │   │   ├── login/
│   │   │   ├── announcement/
│   │   │   ├── category/
│   │   │   ├── statistics/
│   │   │   └── system/
│   │   ├── router/                    # Vue Router 配置
│   │   ├── store/                     # Pinia Store
│   │   ├── utils/                     # 工具函数
│   │   └── App.vue
│   ├── package.json
│   └── vite.config.js
├── backend/                           # 后端项目 (Python FastAPI)
│   ├── app/
│   │   ├── core/                      # 核心配置（数据库、安全、日志）
│   │   ├── api/                       # API 路由层 (FastAPI Router)
│   │   │   └── v1/
│   │   ├── services/                  # 业务逻辑层
│   │   ├── models/                    # SQLAlchemy ORM 模型
│   │   ├── schemas/                   # Pydantic 数据校验/序列化
│   │   ├── crud/                      # 数据库 CRUD 封装
│   │   ├── deps/                      # FastAPI Depends 依赖注入
│   │   ├── middleware/                # 中间件（审计日志、CORS）
│   │   ├── jobs/                      # APScheduler 定时任务
│   │   └── utils/                     # 工具函数
│   ├── alembic/                       # Alembic 迁移配置
│   │   └── versions/                  # 迁移脚本
│   ├── tests/                         # pytest 测试
│   ├── main.py                        # FastAPI 应用入口
│   ├── requirements.txt               # Python 依赖
│   └── Dockerfile-backend
├── docker/
│   ├── docker-compose.yml
│   ├── Dockerfile-backend
│   └── Dockerfile-frontend
├── docs/                              # 文档
└── README.md
```

## 4. 环境配置

### 4.1 开发环境

| 组件 | 版本 | 说明 |
|------|------|------|
| Python | 3.10+ | FastAPI + SQLAlchemy 要求 |
| Node.js | 18+ | Vue 3 构建 |
| PostgreSQL | 15+ | 开发数据库 |
| Redis | 7+ | 会话缓存（可选） |
| pip | 24+ | Python 包管理 |
| IDE | PyCharm / VS Code | 推荐 |

### 4.2 配置文件

**.env (开发环境)**
```bash
# 数据库
DATABASE_URL=postgresql+asyncpg://dev_user:dev_pass@localhost:5432/announcement_db

# JWT
JWT_SECRET=your-256-bit-secret-key-here
JWT_EXPIRATION=86400  # 24h (seconds)

# 应用
APP_NAME=Corporate Announcement System
DEBUG=true
```

**app/core/config.py**
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET: str
    JWT_EXPIRATION: int = 86400
    APP_NAME: str = "Corporate Announcement System"
    DEBUG: bool = False
    
    class Config:
        env_file = ".env"

settings = Settings()
```

## 5. 数据库选型说明

选择 **PostgreSQL** 的理由：

1. **开源免费**：无商业授权风险，适合企业内部部署。
2. **标准 SQL**：与 SQLAlchemy 兼容性极佳，迁移成本低。
3. **JSON 支持**：富文本内容、灵活配置可存 JSONB，查询高效。
4. **事务与并发**：MVCC 机制支持高并发读写，满足 500 人在线场景。
5. **扩展性**：支持分区表、读写分离，未来数据量增长时可平滑扩展。

**Redis 使用场景**（可选，V2 阶段）：
- JWT 黑名单（登出后失效 Token）
- 用户未读公告计数缓存（减少阅读记录表查询）
- 会话状态存储
