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

## 2. 架构设计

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

### 2.3 分层架构

```
┌─────────────────────────────────────────────┐
│  表现层（Presentation）                      │
│  Vue 3 + Element Plus                        │
│  - 视图组件、表单校验、状态管理               │
└──────────────────────┬──────────────────────┘
                       │ HTTP / JSON
┌──────────────────────▼──────────────────────┐
│  接入层（Router）                            │
│  FastAPI APIRouter                           │
│  - 参数校验（Pydantic）、统一响应封装         │
│  - 异常处理（HTTPException + 全局处理器）      │
└──────────────────────┬──────────────────────┘
                       │
┌──────────────────────▼──────────────────────┐
│  安全层（Security）                          │
│  OAuth2PasswordBearer + JWT Middleware       │
│  - JWT Token 校验（HTTPBearer）               │
│  - Authorization（FastAPI Depends 依赖注入）   │
└──────────────────────┬──────────────────────┘
                       │
┌──────────────────────▼──────────────────────┐
│  业务层（Service）                           │
│  - AnnouncementService                       │
│  - ReadRecordService                         │
│  - CommentService                            │
│  - PushService                               │
│  - StatisticsService                         │
└──────────────────────┬──────────────────────┘
                       │
┌──────────────────────▼──────────────────────┐
│  数据层（Repository / ORM）                  │
│  SQLAlchemy 2.0 Async + Alembic              │
│  - SQLAlchemy CRUD 基础操作                  │
│  - select / where / join 复杂查询            │
└──────────────────────┬──────────────────────┘
                       │
┌──────────────────────▼──────────────────────┐
│  数据存储（Database）                        │
│  PostgreSQL 15                               │
│  - 主库：业务数据                            │
│  - Alembic 版本控制                          │
└─────────────────────────────────────────────┘
```

### 2.4 模块职责

| 模块 | 职责 | 代表文件 |
|------|------|--------|
| Router | 接收请求、参数校验、调用 Service、返回响应 | `announcement.py` (APIRouter) |
| Service | 业务逻辑编排、事务管理、数据转换 | `announcement_service.py` |
| Repository | 数据库访问、查询封装 | SQLAlchemy `CRUDBase` |
| Model | 数据模型、ORM 映射 | `announcement.py` (SQLAlchemy Model) |
| Schema | 接口入参/出参对象 | `announcement_schemas.py` (Pydantic) |
| Security | 认证、授权、JWT 处理 | `security.py` (OAuth2 + JWT) |
| Middleware | 审计日志、性能监控 | `audit_middleware.py` |
| Job | 定时任务 | `archive_job.py` (APScheduler) |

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

## 5. 数据库设计

### 5.1 选型说明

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

### 5.2 实体关系

```
┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│ department  │◄──────┤    user     │◄──────┤    role     │
│    (部门)    │ 1:N   │   (用户)     │ N:M   │   (角色)     │
└─────────────┘       └──────┬──────┘       └─────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│announcement │    │ read_record │    │   comment   │
│   (公告)     │    │  (阅读记录)  │    │   (评论)     │
└──────┬──────┘    └─────────────┘    └─────────────┘
       │
       ├─► announcement_scope (推送范围，N:M 部门)
       ├─► attachment (附件，1:N)
       ├─► announcement_category (分类，N:1)
       └─► audit_log / reminder (审计/催读)
```

### 5.3 核心表结构

**user（用户表）**
| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT PK | 主键 |
| username | VARCHAR(64) | 登录名 |
| password | VARCHAR(128) | bcrypt 加密密码 |
| real_name | VARCHAR(64) | 真实姓名 |
| email | VARCHAR(128) | 邮箱 |
| phone | VARCHAR(32) | 电话 |
| avatar_url | VARCHAR(256) | 头像 URL |
| department_id | BIGINT FK | 所属部门 |
| status | SMALLINT | 0-禁用 1-启用 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

**role（角色表）**
| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT PK | 主键 |
| name | VARCHAR(64) | 角色名称 |
| code | VARCHAR(64) | ROLE_EMPLOYEE / DEPT_ADMIN / SYS_ADMIN |
| description | VARCHAR(256) | 描述 |
| status | SMALLINT | 0-禁用 1-启用 |

**user_role（用户角色关联）**
| 字段 | 类型 | 说明 |
|------|------|------|
| user_id | BIGINT FK | 用户 ID |
| role_id | BIGINT FK | 角色 ID |
| PK(user_id, role_id) | | 联合主键 |

**department（部门表）**
| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT PK | 主键 |
| name | VARCHAR(128) | 部门名称 |
| code | VARCHAR(64) | 部门编码 |
| parent_id | BIGINT FK | 父部门 ID（自关联） |
| path | VARCHAR(512) | 层级路径（如 /1/2/5） |
| status | SMALLINT | 0-禁用 1-启用 |

**announcement_category（公告分类）**
| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT PK | 主键 |
| name | VARCHAR(64) | 分类名称 |
| code | VARCHAR(64) | 编码 |
| sort_order | INT | 排序 |
| status | SMALLINT | 0-禁用 1-启用 |

**announcement（公告表）**
| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT PK | 主键 |
| title | VARCHAR(256) | 标题 |
| content | TEXT | 富文本内容 |
| summary | VARCHAR(512) | 摘要 |
| cover_image | VARCHAR(256) | 封面图 URL |
| category_id | BIGINT FK | 分类 ID |
| publisher_id | BIGINT FK | 发布人 ID |
| priority | VARCHAR(16) | NORMAL / URGENT / TOP |
| status | VARCHAR(16) | DRAFT / PUBLISHED / ARCHIVED |
| scope_type | VARCHAR(16) | ALL / DEPARTMENT |
| effective_date | DATE | 生效日期 |
| expiry_date | DATE | 过期日期 |
| is_comment_enabled | BOOLEAN | 是否允许评论 |
| view_count | INT | 浏览次数 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

**announcement_scope（推送范围）**
| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT PK | 主键 |
| announcement_id | BIGINT FK | 公告 ID |
| department_id | BIGINT FK | 部门 ID |

**read_record（阅读记录）**
| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT PK | 主键 |
| announcement_id | BIGINT FK | 公告 ID |
| user_id | BIGINT FK | 用户 ID |
| read_status | VARCHAR(16) | UNREAD / READ |
| read_time | TIMESTAMP | 阅读时间 |
| created_at | TIMESTAMP | 创建时间 |
| UK(announcement_id, user_id) | | 联合唯一索引 |

**comment（评论表）**
| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT PK | 主键 |
| announcement_id | BIGINT FK | 公告 ID |
| user_id | BIGINT FK | 用户 ID |
| content | TEXT | 评论内容 |
| parent_id | BIGINT FK | 父评论 ID（自关联） |
| like_count | INT | 点赞数 |
| status | SMALLINT | 0-删除 1-正常 |
| created_at | TIMESTAMP | 创建时间 |

**attachment（附件表）**
| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT PK | 主键 |
| announcement_id | BIGINT FK | 公告 ID |
| file_name | VARCHAR(256) | 原始文件名 |
| file_path | VARCHAR(512) | 存储路径 |
| file_size | BIGINT | 文件大小（字节） |
| mime_type | VARCHAR(128) | MIME 类型 |
| created_at | TIMESTAMP | 创建时间 |

**audit_log（审计日志）**
| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT PK | 主键 |
| user_id | BIGINT | 操作用户 |
| operation | VARCHAR(128) | 操作描述 |
| module | VARCHAR(64) | 功能模块 |
| request_url | VARCHAR(256) | 请求 URL |
| request_method | VARCHAR(16) | HTTP 方法 |
| ip | VARCHAR(64) | 客户端 IP |
| params | TEXT | 请求参数 |
| result | TEXT | 响应结果（脱敏） |
| duration | INT | 执行时长（ms） |
| created_at | TIMESTAMP | 创建时间 |

## 6. 核心业务流程

### 6.1 公告发布流程

```
用户(部门管理员) → 前端
  → POST /api/announcements
    → JWT Middleware 校验 Token
      → Depends(require_role("DEPT_ADMIN"))
        → announcement_router.create()
          → AnnouncementService.publish()
            → 校验部门权限
            → 保存 Announcement
            → 保存 AnnouncementScope（推送范围）
            → 生成 ReadRecord（全员未读初始化）
              → Audit Middleware 记录操作
                → 返回 201 Created
                  → 前端跳转公告列表
```

### 6.2 用户阅读公告流程

```
用户(普通员工) → 前端
  → GET /api/announcements/{id}
    → JWT Middleware 校验
      → announcement_router.get_detail()
        → 校验用户是否在推送范围内
          → 返回公告详情
            → 前端展示详情
              → 前端自动调用 POST /api/read-records/{id}/read
                → ReadRecordService.mark_as_read()
                  → 更新 read_record 状态为 READ
                    → 返回成功
```

### 6.3 登录弹窗提醒流程

```
用户 → 前端登录页
  → POST /api/auth/login
    → 校验用户名密码
      → 返回 JWT Token
        → 前端存储 Token
          → 自动调用 GET /api/announcements/unread-popup
            → 查询该用户未读且被推送的公告
              → 返回未读列表（最多 5 条）
                → 前端展示 el-dialog 弹窗
                  → 用户点击"查看全部" → 跳转公告列表
```

## 7. 接口契约

### 7.1 认证接口

**POST /api/auth/login**
- Request: `{ "username": "string", "password": "string" }`
- Response: `{ "token": "string", "type": "Bearer", "expiresIn": 86400 }`

**POST /api/auth/refresh**
- Request: Header `Authorization: Bearer <token>`
- Response: `{ "token": "string", "expiresIn": 86400 }`

### 7.2 公告接口

**POST /api/announcements**
- 权限: DEPT_ADMIN / SYS_ADMIN
- Request: `{ "title": "string", "content": "html", "categoryId": 1, "priority": "NORMAL", "scopeType": "DEPARTMENT", "departmentIds": [1,2], "effectiveDate": "2026-08-01", "expiryDate": "2026-08-31", "isCommentEnabled": true }`
- Response: `{ "id": 1, "title": "...", ... }`

**GET /api/announcements**
- 权限: 所有登录用户（自动过滤推送范围）
- Query: `?page=0&size=10&categoryId=1&keyword=xxx&startDate=2026-08-01&endDate=2026-08-31`
- Response: `{ "content": [...], "totalElements": 100, "totalPages": 10 }`

**GET /api/announcements/{id}**
- 权限: 被推送的用户
- Response: 公告详情 + 附件列表 + 评论列表

**GET /api/announcements/unread-popup**
- 权限: 所有登录用户
- Response: `{ "unreadCount": 5, "announcements": [{ "id": 1, "title": "..." }] }`

### 7.3 阅读记录接口

**POST /api/read-records/{announcementId}/read**
- 权限: 被推送的用户
- Response: `{ "success": true }`

**GET /api/read-records/statistics**
- 权限: 公告发布者 / DEPT_ADMIN / SYS_ADMIN
- Query: `?announcementId=1`
- Response: `{ "totalReaders": 100, "readCount": 80, "unreadCount": 20, "readRate": 0.8 }`

**GET /api/read-records/unread-users**
- 权限: 公告发布者 / DEPT_ADMIN / SYS_ADMIN
- Query: `?announcementId=1`
- Response: `[{ "userId": 1, "username": "...", "realName": "...", "departmentName": "..." }]`

### 7.4 催读接口

**POST /api/read-records/remind**
- 权限: DEPT_ADMIN / SYS_ADMIN
- Request: `{ "announcementId": 1, "userIds": [2, 3] }`
- Response: `{ "remindedCount": 2 }`

## 8. RBAC 权限设计

### 8.1 角色定义

| 角色编码 | 名称 | 权限范围 |
|----------|------|---------|
| ROLE_EMPLOYEE | 普通员工 | 阅读被推送的公告、评论、点赞 |
| ROLE_DEPT_ADMIN | 部门管理员 | 员工权限 + 发布本部门公告、查看本部门统计、催读本部门 |
| ROLE_SYS_ADMIN | 系统管理员 | 全部权限（全员公告、分类管理、用户管理、系统配置） |

### 8.2 权限表达式

```python
# 接口级权限 —— 使用 FastAPI Depends
def require_role(*roles: str):
    def checker(current_user: User = Depends(get_current_user)):
        if not any(r in current_user.roles for r in roles):
            raise HTTPException(status_code=403, detail="权限不足")
        return current_user
    return Depends(checker)

# 使用示例
@router.post("/categories", dependencies=[require_role("SYS_ADMIN")])
async def create_category(...): ...

@router.post("/announcements", dependencies=[require_role("DEPT_ADMIN", "SYS_ADMIN")])
async def publish_announcement(...): ...

# 数据级权限 —— 自定义依赖
def require_announcement_permission(perm: str):
    def checker(
        announcement_id: int,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
    ):
        announcement = await get_announcement_or_404(db, announcement_id)
        if not check_data_permission(current_user, announcement, perm):
            raise HTTPException(status_code=403, detail="无权访问此公告")
        return announcement
    return Depends(checker)
```

### 8.3 数据范围控制

| 角色 | 公告列表范围 | 阅读统计范围 | 用户管理范围 |
|------|-------------|-------------|-------------|
| ROLE_EMPLOYEE | 被推送的公告 | 无 | 仅自己 |
| ROLE_DEPT_ADMIN | 被推送的 + 本部门发布的 | 本部门发布的公告 | 本部门用户 |
| ROLE_SYS_ADMIN | 全部 | 全部 | 全部 |

**实现方式**：在 Service 层通过依赖注入 `current_user` 和 `db` 会话，根据用户角色动态构建查询条件。

## 9. 核心机制详细设计

### 9.1 弹窗提醒的实现方案

**触发时机**：用户登录成功后，前端 Pinia Store 自动调用后端接口获取未读公告。

**后端实现**：
```python
from fastapi import Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, not_, exists

@router.get("/unread-popup")
async def get_unread_popup(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # 1. 获取当前用户 ID 和部门 ID
    user_id = current_user.id
    dept_id = current_user.department_id
    
    # 2. 查询未读公告
    # 条件：status = PUBLISHED 
    # AND (scope_type = ALL OR department_id IN (SELECT department_id FROM announcement_scope WHERE announcement_id = a.id))
    # AND effective_date <= NOW <= expiry_date
    # AND NOT EXISTS (SELECT 1 FROM read_record WHERE announcement_id = a.id AND user_id = ? AND read_status = 'READ')
    stmt = (
        select(Announcement)
        .where(Announcement.status == AnnouncementStatus.PUBLISHED)
        .where(Announcement.effective_date <= func.now())
        .where(Announcement.expiry_date >= func.now())
        .where(
            (Announcement.scope_type == ScopeType.ALL) |
            exists().where(
                AnnouncementScope.announcement_id == Announcement.id,
                AnnouncementScope.department_id == dept_id
            )
        )
        .where(
            not_(exists().where(
                ReadRecord.announcement_id == Announcement.id,
                ReadRecord.user_id == user_id,
                ReadRecord.read_status == ReadStatus.READ
            ))
        )
        .order_by(
            case(
                (Announcement.priority == Priority.URGENT, 1),
                (Announcement.priority == Priority.TOP, 2),
                else_=3
            ),
            Announcement.created_at.desc()
        )
        .limit(5)
    )
    result = await db.execute(stmt)
    unread_list = result.scalars().all()
    
    # 3. 按优先级排序（URGENT > TOP > NORMAL），再按时间倒序
    return {"unreadCount": len(unread_list), "announcements": unread_list}
```

**前端实现**：
```typescript
// Pinia Store
const useAnnouncementStore = defineStore('announcement', {
  actions: {
    async fetchUnreadPopup() {
      const { data } = await api.get('/announcements/unread-popup');
      if (data.unreadCount > 0) {
        this.unreadPopup = data;
        this.showPopup = true;
      }
    }
  }
});

// App.vue 登录成功后调用
onMounted(() => {
  if (isLoggedIn) {
    announcementStore.fetchUnreadPopup();
  }
});
```

**弹窗交互**：
- 展示最多 5 条未读公告标题
- 点击标题直接跳转详情页（自动标记已读）
- 点击"查看全部"跳转公告列表
- 点击"不再提醒"关闭弹窗（仅本次会话）

### 9.2 自动归档的触发机制

**方案选择**：APScheduler 定时任务（而非事件驱动）。

**理由**：
- "过期即归档"是明确的时间规则，定时任务更可靠。
- 事件驱动（如消息队列）增加系统复杂度，对于单一规则收益不大。
- 定时任务天然幂等，失败后可重试。

**实现**：
```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import select, update

scheduler = AsyncIOScheduler()

@scheduler.scheduled_job(CronTrigger(hour=2, minute=0))  # 每天凌晨 2:00
async def archive_expired_announcements():
    async with async_session() as db:
        # 1. 查询已过期且未归档的公告
        stmt = select(Announcement).where(
            Announcement.status == AnnouncementStatus.PUBLISHED,
            Announcement.expiry_date < date.today()
        )
        result = await db.execute(stmt)
        expired = result.scalars().all()
        
        # 2. 批量更新状态为 ARCHIVED
        for ann in expired:
            ann.status = AnnouncementStatus.ARCHIVED
            ann.is_comment_enabled = False  # 关闭评论
        
        await db.commit()
        
        # 3. 记录日志
        logger.info(f"Archived {len(expired)} expired announcements")
```

**补偿机制**：
- 任务失败不影响业务，次日再次执行时会扫描所有符合条件的记录。
- 可配置任务开关（`@ConditionalOnProperty`），便于手动控制。

### 9.3 未读催读的实现方式

**数据基础**：`read_record` 表已天然记录每位员工的阅读状态，催读只需反查未读人员。

**后端接口**：
```python
@router.get("/unread-users")
async def get_unread_users(
    announcement_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # 1. 校验公告是否存在且属于当前管理员权限范围
    announcement = await get_announcement_or_404(db, announcement_id)
    check_data_permission(current_user, announcement)
    
    # 2. 查询未读人员
    stmt = select(User).join(
        ReadRecord,
        and_(
            ReadRecord.user_id == User.id,
            ReadRecord.announcement_id == announcement_id,
            ReadRecord.read_status == ReadStatus.UNREAD
        )
    )
    result = await db.execute(stmt)
    return result.scalars().all()

@router.post("/remind")
async def remind_unread_users(
    request: RemindRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # 1. 批量插入催读记录
    reminders = [
        Reminder(announcement_id=request.announcement_id, user_id=user_id)
        for user_id in request.user_ids
    ]
    db.add_all(reminders)
    await db.commit()
    
    # 2. （扩展）触发站内通知/邮件/企微 Webhook
    await notification_service.send_remind_notification(request)
    
    return {"remindedCount": len(reminders)}
```

**催读通知方式（渐进实现）**：

| 版本 | 方式 | 说明 |
|------|------|------|
| V1 | 站内提醒 | 插入 reminder 记录，用户再次登录时弹窗优先展示被催读公告 |
| V2 | 邮件通知 | 配置 SMTP，批量发送催读邮件 |
| V3 | 企微/钉钉 | 接入 Webhook，发送应用消息 |

**前端交互**：
- 管理员在公告详情页点击"阅读统计"按钮
- 弹出 Drawer/Dialog，展示阅读率、已读/未读人数
- 切换到"未读名单"页签，展示未读人员表格
- 勾选人员后点击"催读"按钮，确认后发送请求
- 展示催读成功提示

**权限控制**：
- 仅公告发布者、部门管理员（本部门公告）、系统管理员可见"催读"入口
- 通过 FastAPI `Depends` + 自定义权限校验函数实现数据级权限校验
