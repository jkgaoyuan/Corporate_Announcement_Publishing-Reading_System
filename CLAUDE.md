     
  ---
     
  # Claude 开发进度归档协议和构建规范

  > 本文件只保留**协议定义**、**最近 3 条进度摘要**和**滚动待办池**。
  > 完整历史会话记录见 `.claude/sessions/*.md`，技术决策见 `.claude/decisions.md`。

  ---

  ## 构建规范
  所有 Dockerfile 必须内置大陆镜像源替换（sed 修改 sources.list / 配置 registry），确保无外部依赖即可构建。默认使用阿里云/清华源，多阶段构建每个阶段都要处理。

  ---

  ## 引用规范（执行任务前必读）

  - **生成测试用例前**：先读取 `./testing-guidelines.md`，
    遵循其中的设计方法、优先级定义、ID 命名体系和前后端代码模式。
  - **归档进度前**：遵循本文件上方的「归档触发条件」与「执行步骤」。
 
  ---


  ## 一、归档触发条件

  | 类型 | 条件 | 归档深度 |
  |------|------|----------|
  | **主动** | 用户说"退出"、"保存"、"结束"、"bye"或要求总结/保存进度 | 完整归档 |
  | **主动** | 单次回复后检测到会话即将终止 | 完整归档 |
  | **兜底** | 连续 10 分钟无用户新消息，或单轮响应超过 5 分钟 | 轻量归档（仅记录时间、分支、未提交变更、进行中任务标题） |

  ---

  ## 二、执行步骤

  1. **审计代码变更**
     - 运行 `git status --short` 和 `git diff --stat`（或等效检查）
     - 区分**已提交变更**（有 commit hash）和**未提交变更**（working tree）
     - 如无代码变更，跳过"代码变更清单"，仅记录对话内容进度

  2. **总结进度**
     - 提取：已完成 / 进行中 / 阻塞项
     - 对比上次归档的测试数据，计算增量（+N）

  3. **写入独立会话文件**
     - 路径：`.claude/sessions/YYYY-MM-DD-HHMM.md`
     - 按第三节"会话文件格式"填写

  4. **更新索引与待办池**
     - 在 `CLAUDE.md` 的"📋 最近进度"区域顶部插入新摘要，保留最多 **3 条**
     - 超出 3 条的旧摘要移至 `.claude/sessions/index.md`
     - 同步更新"🎯 滚动待办池"：将本次产生的后续任务按 P0/P1/P2 纳入，并更新已有任务状态

  5. **向用户汇报**
     - 3 句话总结本次成果
     - 1 句话说明待办池当前最高优先级项

  ---

  ## 三、会话文件格式（`.claude/sessions/YYYY-MM-DD-HHMM.md`）

  ### 1. 元信息头部
  ```markdown
  ---
  session_date: 2026-08-03 14:30
  branch: main
  commit: a1b2c3d  (若无则为 "未提交")
  status: completed | interrupted | timed_out
  ---

  2. 变更摘要

  一句话概括本次核心成果。

  3. 代码变更

  - 优先引用 commit：如有提交，直接写 commit hash + message，不再重复文件表格
  - **Commit**: `a1b2c3d` feat: add notification bell dropdown
  - **范围**: `frontend/src/components/` + `frontend/src/api/hooks.ts`
  - **Diff 摘要**: 新增 NotificationsBell 组件，接入 useNotifications hook，Badge 未读数轮询
  - 仅在以下情况使用文件表格：未提交变更、跨 3 个以上目录的零散修改、无法用一个 commit 概括的批量重构
  | 操作 | 文件路径 | 说明 |
  |------|----------|------|
  | 修改 | `backend/app/main.py` | 临时调试端口 |

  4. 构建与测试（必须含增量对比）

  记录命令 + 结果 + 与上次的增量：
  - **后端**: `pytest` 152 passed (+2 较上次, 新增 test_auth.py 2)
  - **前端**: `vitest run` 41 passed (+2 较上次)
  - **Docker**: `docker compose build` 成功

  5. 当前进度（统一状态符号）

  ┌──────┬────────────────────────────────┐
  │ 符号 │              含义              │
  ├──────┼────────────────────────────────┤
  │ [x]  │ 已完成（已提交并通过验证）     │
  ├──────┼────────────────────────────────┤
  │ [~]  │ 进行中（有未提交代码或待验证） │
  ├──────┼────────────────────────────────┤
  │ [ ]  │ 待开始                         │
  ├──────┼────────────────────────────────┤
  │ [-]  │ 已放弃 / 决定不做              │
  └──────┴────────────────────────────────┘

  示例：
  - [x] Task 1：登录页重构
  - [~] Task 2：看板拖拽乐观更新（剩余回滚测试未写）
  - [ ] Task 3：WebSocket 实时通知

  6. 关键决策（ADR，跨会话需同步到 .claude/decisions.md）

  记录"为什么选择方案 A 而不是 B"，以及 workaround：
  - **DEC-042**: 降级 pytest-asyncio 1.4.0 → 0.23.8
    - **原因**: 1.4.0 移除对 `@pytest.fixture` 的 async 支持，与现有 40+ 测试不兼容
    - **影响范围**: `tests/backend/conftest.py`
    - **回滚条件**: 待 pytest-asyncio 2.x 兼容后统一升级，预计 2026 Q4 评估

  7. 环境偏差（结构化，必填）

  - **Python**: 3.10.10（计划 3.12，因 SQLAlchemy 限制暂缓）
  - **Node**: 20.11.0（正常）
  - **依赖变更**: pytest 9.1.1 → 8.4.2, pytest-asyncio 1.4.0 → 0.23.8
  - **其他**: 无

  8. 阻塞点与风险

  - **阻塞**: 前端 `msw` 与 Vitest 3 不兼容，拦截器未生效（P1）
  - **风险**: Docker 构建时 npm 源偶发超时，已加 `--maxsockets 1` 缓解

  ---

  ## 📋 最近进度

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

  ---
  四、滚动待办池（CLAUDE.md 中维护，跨会话累积）

  ▎ 不是每次新建，而是滚动更新已有条目。已完成的条目保留 1 次归档后移除。

  ### 🎯 滚动待办池

  | ID | 事项 | 优先级 | 状态 | 引入会话 | 备注 |
  |----|------|--------|------|----------|------|
  | T15 | Docker compose 端到端走查 | P1 | [x] | 2026-07-26 | 全链路验证通过，修复 migration 缺失表 |
  | M3-T1 | 自动归档定时任务 | P1 | [x] | 2026-08-04 | APScheduler 每日凌晨归档已完成 |
  | M3-T2 | 统计报表后端 | P1 | [x] | 2026-08-04 | 聚合查询 API 已完成，81 passed |
  | M3-T3 | 统计报表前端 | P2 | [x] | 2026-08-04 | ECharts 看板已完成 |
  | M3-T4 | Excel/CSV 导出 | P1 | [x] | 2026-08-04 | openpyxl 导出已完成，84 passed |
  | M3-T5 | 操作审计日志后端 | P0 | [x] | 2026-08-04 | Middleware + 查询 API 已完成，76 passed |
  | M3-T6 | 审计日志查询前端 | P2 | [x] | 2026-08-04 | Element Plus 表格已完成 |
  | M3-T8 | 生产环境配置 | P2 | [x] | 2026-08-04 | `.env.example`、连接池已完成 |
  | M3-T9 | 端到端测试与 Bug 修复 | P1 | [x] | 2026-08-04 | 安全/性能基线测试已完成，88 passed |
  
  

  维护规则：
  - 新任务从会话摘要中提取，按优先级插入
  - 状态更新时同步修改 [] 符号，不要重复添加同名任务
  - 已完成（[x]）的任务在下一次归档时从池中移除，移入对应会话文件的"已完成"列表

  ---
  五、文件结构规范

  .claude/
  ├── CLAUDE.md              # 本协议 + 最近 3 条摘要 + 滚动待办池
  ├── decisions.md           # 跨会话关键决策（ADR）索引
  ├── sessions/
  │   ├── index.md           # 超出 3 条的历史摘要索引（按时间倒序）
  │   ├── 2026-07-26-1630.md
  │   ├── 2026-07-26-1702.md
  │   └── ...

  ---
  六、兜底归档的轻量格式

  当触发"兜底"条件（超时/断线）时，不要求完整格式，只需在 .claude/sessions/ 写入：

  ---
  session_date: 2026-08-03 15:45
  branch: main
  commit: 未提交
  status: timed_out
  ---

  ### 会话中断
  - **原因**: 用户 10 分钟无响应 / 网络超时 / 单轮响应截断
  - **进行中任务**: Task 3 WebSocket 通知（写到 `frontend/src/stores/notifications.ts` 第 42 行）
  - **未提交变更**: `frontend/src/stores/notifications.ts`（M 未暂存）
  - **下次恢复建议**: 继续完成 notifications store 的 `useWebSocket` hook 接入

  ---
  七、清理与归档过期记录的机制

  - 自动：每次新归档时，CLAUDE.md 只保留最近 3 条摘要，旧摘要按日期追加到 .claude/sessions/index.md
  - 手动：每满 30 条会话文件，建议将最早 10 条压缩为 .claude/sessions/archive-2026-Q3.md
  - 保留期限：所有 .claude/sessions/*.md 保留至少 90 天，之后可归档到 archive/

  ---