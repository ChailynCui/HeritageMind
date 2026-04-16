# HeritageMind

HeritageMind 是一个面向中国非物质文化遗产内容展示、互动参与与 AI 创作辅助的前后端分离项目。

仓库地址：`https://github.com/ChailynCui/HeritageMind`

项目希望把“非遗资料展示”和“智能内容生成”结合起来，让用户不仅能浏览项目、了解背景，也能通过 AI 改写、问答、故事投稿、纠错反馈等方式更主动地参与文化传播。

## Features

- 地图化探索非遗项目，支持关键词、类别、地区筛选
- 查看项目详情、关联内容、历史时间轴与相关信息
- 用户注册登录、收藏、纠错投稿、故事分享
- AI 创作中心，支持基于非遗项目生成多风格文案
- AI 对话能力，支持结合站内资料与联网搜索回答问题
- 管理后台支持项目维护、时间轴编辑、故事审核、纠错审核

## Tech Stack

### Frontend

- Vue 3
- Vite
- Vue Router
- Pinia
- Axios
- Tailwind CSS
- ECharts
- MapLibre GL

### Backend

- FastAPI
- SQLAlchemy Async
- MySQL
- Pydantic
- Uvicorn
- JWT
- Passlib + bcrypt

### AI

- OpenAI-compatible LLM API
- Optional local model bridge
- Optional web search enhanced answering

## Project Structure

```text
.
├─ README.md
├─ fy/                 # FastAPI backend
│  ├─ config/
│  ├─ crud/
│  ├─ dependencies/
│  ├─ docs/
│  ├─ models/
│  ├─ routers/
│  ├─ schemas/
│  ├─ services/
│  ├─ sql/
│  ├─ tests/
│  ├─ .env.example
│  ├─ main.py
│  └─ requirements.txt
└─ fy-fe/              # Vue frontend
   ├─ public/
   ├─ src/
   ├─ package.json
   └─ vite.config.js
```

## Main Pages

- `/` 首页地图探索
- `/detail/:projectId` 项目详情页
- `/ai` AI 创作中心
- `/ai/chat` AI 对话
- `/ai/history` AI 历史记录
- `/favorites` 我的收藏
- `/my` 个人中心
- `/admin` 管理后台

## Quick Start

### Requirements

- Node.js `20.19+`
- Python `3.10+`
- MySQL `8.x`

### 1. Start Backend

```bash
cd fy
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Copy environment variables:

```bash
copy .env.example .env
```

Run the backend:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Available endpoints after startup:

- `http://127.0.0.1:8000/hello`
- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/redoc`

### 2. Initialize Database

Create database:

```sql
CREATE DATABASE fy DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
```

Then run:

```bash
mysql -h 127.0.0.1 -P 3306 -u root -p fy < sql/create_table.sql
mysql -h 127.0.0.1 -P 3306 -u root -p fy < sql/test.sql
```

### 3. Start Frontend

```bash
cd fy-fe
npm install
npm run dev
```

The frontend proxies `/api` requests to `http://127.0.0.1:8000` in development.

## Environment Variables

Environment config file: [fy/.env.example](/e:/comp/fy/fy/.env.example)

### Database

- `DB_HOST`
- `DB_PORT`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `DB_CHARSET`
- `DB_ECHO`

### LLM

- `LLM_API_KEY`
- `LLM_BASE_URL`
- `LLM_MODEL`
- `LLM_TIMEOUT`
- `LLM_MAX_HISTORY`
- `LLM_TEMPERATURE`

### Web Search

- `WEB_SEARCH_PROVIDER`
- `WEB_SEARCH_API_KEY`
- `WEB_SEARCH_BASE_URL`
- `WEB_SEARCH_TIMEOUT`

### Local Model Bridge

- `FY_LOCAL_MODEL_PATH`
- `FY_LOCAL_MODEL_MODULE`
- `FY_LOCAL_MODEL_FUNCTION`

## API Modules

- `/auth` 用户注册、登录、鉴权信息
- `/explore` 项目列表、详情、关联内容、时间轴、浏览记录
- `/user` 收藏、纠错、故事投稿、个人记录
- `/ai` 文案生成、生成记录、AI 对话
- `/admin` 项目维护、时间轴维护、审核管理

Unified response format:

```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

## Future Improvements

- 更完整的 RAG / 向量检索支持
- 多媒体素材上传与展示
- Docker 部署
- CI / 测试流程完善
- 权限和审计能力增强

## License

This project is currently for study / demo / course design usage. Add a license file if you plan to open-source it formally.
