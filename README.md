# xcrm

面向「全美高校学生社团合作」线索的轻量 CRM：客户资料、沟通概述（含邮件/消息摘录）、下载跟踪，并提供按时间线拼接的 **记忆文本** 接口，便于外部 AI 拉取上下文做持续跟进与转化复盘。

需求来源：[CRM AGENT 说明文档](https://docs.google.com/document/d/19TuVSaEcxtjTx0-hj6S4plpXvmdZPG-4THt5VEA9kcE/edit)。

## 技术栈

- 后端：FastAPI + SQLModel
- 数据库：本地 **SQLite**（默认路径 `backend/data/crm.sqlite3`，可通过环境变量 `DATABASE_URL` 覆盖）

## 本地运行

### 使用 Makefile（推荐）

```bash
make backend-setup
make frontend-setup
make seed-force
make import-demo-school-clubs
make dev
```

或分别启动：

```bash
make backend-dev
make frontend-dev
```

浏览器打开 `http://localhost:5173`。Vite 已将 `/api` 代理到 `http://127.0.0.1:8000`。

前端「Club intel」页面：`http://localhost:5173/club-intel`（调用 `GET /api/club-research`，支持页面内关键词筛选）。

## API 摘要

- `GET /api/customers`：列表，支持 `q`、`status`
- `POST /api/customers`：创建客户
- `GET/PATCH/DELETE /api/customers/{id}`：读写删
- `GET/POST /api/customers/{id}/communications`：沟通记录
- `PATCH/DELETE /api/communications/{id}`
- `GET/POST /api/customers/{id}/downloads`：下载跟踪
- `PATCH/DELETE /api/downloads/{id}`
- `GET /api/customers/{id}/memory`：合并资料与沟通概述的纯文本，供 AI 使用
- `GET /api/club-research`：学校/社团 outreach 结构化情报（`ClubResearch` 表）

## 数据模型（概念）

- **Customer**：名称、学校/社团、LinkedIn、邮箱、电话、其他联系方式、备注、状态
- **Communication**：渠道、主题、**概述**（必填）、正文/邮件摘录、结果、时间
- **DownloadEvent**：资源名称、说明、发生时间

## Workflow

任务：读取 list.csv 挑选前 [100] 个知名的美国学校。
操作：使用浏览器工具查找该校科技/创业类社团的名称、官网、以及现任主席/负责人的姓名, Linkedin,email。 跳过数据库内已有的学校。
输出：将搜集到的结构化信息存入数据库。

