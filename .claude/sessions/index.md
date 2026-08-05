# 历史进度索引

**2026-08-04 19:28** — T15 Docker Compose 端到端走查完成，发现并修复 migration 缺失表问题。
- 后端/前端/数据库/Redis 容器全部正常启动
- 登录 → 创建公告 → 搜索/置顶/归档 → 评论 → 附件上传/下载 → 阅读统计 全链路验证通过
- 发现问题：alembic init_schema 缺少 attachment/comment 表，已新增 migration 并提交 `ca45409`
- 会话文件：`.claude/sessions/2026-08-04-1928.md`

**2026-08-04 16:00** — M1 前后端测试套件补全完成，pytest 50 passed + vitest 15 passed。
- 后端：auth / announcement / category / read_record / unauthorized / e2e 共 50 条
- 前端：api request / auth store / router / AnnouncementListView 共 15 条
- 修复了 3 个测试暴露的问题：title min_length、password 长度、pagination 断言笔误
- 会话文件：`.claude/sessions/2026-08-04-1600.md`

**2026-08-04 15:45** — 确认 M1 测试现状：无正式测试套件，已梳理已有验证清单与待补测试建议。
  - `.superpowers/sdd/progress.md` 更新为 M1 COMPLETE
  - 后端/前端均缺少 pytest/vitest 测试
  - 建议补全 auth + announcement + read_record 核心路径测试后再进入 M2
  - 会话文件：`.claude/sessions/2026-08-04-1545.md`

**2026-08-04 13:15** — M2 全部 8 项功能开发完成并提交，后端 67 passed + 前端 22 passed。
- M2-1 富文本编辑器（Quill + DOMPurify）
- M2-2 附件上传/下载（本地存储 + multipart）
- M2-3 评论系统（嵌套回复 + 开关控制）
- M2-4 搜索功能（keyword/category/priority）
- M2-5 置顶公告（TOP 优先排序）
- M2-6 归档功能（status ARCHIVED/PUBLISHED）
- M2-7 阅读统计（read_count/total/read_rate）
- M2-8 弹窗通知（60s 轮询 + ElNotification）
- 会话文件：`.claude/sessions/2026-08-04-1315.md`

**2026-08-04 00:18** — 后端技术栈从 Java/Spring Boot 迁移至 Python/FastAPI，全部设计文档与里程碑计划已同步更新。
  - 删除旧 Java 脚手架 (`backend/`)
  - 更新 PRD/PROJECT_DOCS/ARCHITECTURE/TASKS/RISKS 为 Python 技术栈
  - 重写 M1/M2/M3 实现计划（子代理并行完成），后端代码全部改为 FastAPI + SQLAlchemy 2.0 async + Alembic
  - 会话文件：`.claude/sessions/2026-08-04-0018.md`
