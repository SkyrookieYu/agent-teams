# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 專案概述

Book Review API — 使用 FastAPI + SQLite + Pydantic v2 建構的書籍評論系統。
這是一個 **Agent Teams 教學示範專案**，由三個 AI agent（Backend Architect、Test Engineer、DevOps Engineer）協作完成，展示 Claude Code 的多 agent 團隊協作能力。

## 常用指令

```bash
# 啟動開發伺服器（port 8000，自動重載）
uvicorn main:app --reload

# 執行全部測試
pytest

# 執行單一測試檔案
pytest tests/test_books.py

# 執行單一測試函式
pytest tests/test_books.py::test_create_book_success

# 安裝依賴
pip install -r requirements.txt

# Docker 建置與啟動
docker compose up --build
```

## 架構設計

### 統一回應格式（Envelope Pattern）

所有 API 回應都包在統一的信封格式中，這是全專案最核心的約定：

- 成功：`{"status": "ok", "data": ...}` — 透過 `EnvelopeResponse` model 回傳
- 錯誤：`{"status": "error", "detail": "..."}` — 透過 `main.py` 的全域 exception handler 回傳

新增任何 endpoint 時，必須回傳 `EnvelopeResponse(data=...)`，不可直接回傳原始資料。

### 資料庫層

使用原生 `sqlite3`，不使用 ORM：
- `get_db()` 每次回傳新的 connection（`row_factory=sqlite3.Row`），呼叫端負責 `finally: conn.close()`
- 外鍵約束透過 `PRAGMA foreign_keys = ON` 啟用
- 資料庫檔案路徑由環境變數 `DATABASE_URL` 控制，預設為 `books.db`
- Schema 在 app 啟動時透過 lifespan 的 `init_db()` 建立（`CREATE TABLE IF NOT EXISTS`，冪等）
- 所有 SQL 查詢使用 `?` 參數化佔位符

### Router 結構

- `routers/books.py`（prefix: `/books`）：Book CRUD + `GET /books/top-rated`（LEFT JOIN reviews 計算平均分）
- `routers/reviews.py`（prefix: 混合）：Review CRUD，建立評論在 `/books/{book_id}/reviews`，其餘在 `/reviews/{review_id}`
- 所有 handler 為同步函式（非 async），因 sqlite3 不支援 async

### 錯誤處理

三個全域 exception handler 定義在 `main.py`：
- `404`：從 `HTTPException.detail` 取得訊息
- `422`（`RequestValidationError`）：回傳 Pydantic 驗證錯誤的字串
- `500`（泛用 `Exception`）：固定回傳 `"Internal server error"`

Router 中使用 `raise HTTPException(status_code=404, detail="...")` 觸發。

### 測試架構

- 使用 `pytest` + `httpx.AsyncClient` + `ASGITransport` 做 API 整合測試
- `conftest.py` 在 import app 之前先設定 `DATABASE_URL=test_books.db`，確保不污染開發資料庫
- `setup_database` fixture 為 `autouse=True`：每個測試前刪除舊 DB → 建立新表 → 測試 → 清理
- `pyproject.toml` 設定 `asyncio_mode = "auto"`，所有 async 測試函式自動執行
- 測試檔案中有 `_create_book()` / `_create_review()` 輔助函式用於快速建立測試資料

## Agent Teams 教學重點

此專案由三個 agent 在各自的 git worktree 中協作完成：

1. **Backend Architect**：schemas.py → database.py → routers → main.py（其他 agent 的依賴源）
2. **Test Engineer**：等待 schemas 完成後才開始撰寫測試（blockedBy 機制）
3. **DevOps Engineer**：等待 main.py 完成後才能確認 entrypoint 和 port

協作機制包括：TaskCreate/TaskUpdate（任務管理）、blockedBy（依賴控制）、SendMessage（agent 間通訊）、worktree isolation（隔離工作環境）。
