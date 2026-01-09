<!-- OPENSPEC:START -->
# OpenSpec Instructions

These instructions are for AI assistants working in this project.

Always open `@/openspec/AGENTS.md` when the request:
- Mentions planning or proposals (words like proposal, spec, change, plan)
- Introduces new capabilities, breaking changes, architecture shifts, or big performance/security work
- Sounds ambiguous and you need the authoritative spec before coding

Use `@/openspec/AGENTS.md` to learn:
- How to create and apply change proposals
- Spec format and conventions
- Project structure and guidelines

Keep this managed block so 'openspec update' can refresh the instructions.

<!-- OPENSPEC:END -->

# CLAUDE.md

本文件為 Claude Code (claude.ai/code) 提供專案協作指南。

---

## 1. 文件導航

### 專案文件索引

- **CLAUDE.md** (本文件): AI 協作指南,包含架構設計、開發規範、技術決策
- **README.md**: 專案簡介,面向人類使用者的快速導覽
- **pyproject.toml**: 專案配置檔,定義依賴與 Python 版本需求
- **main.py**: 應用程式入口,初始化 Qt 應用與 qasync 事件循環
- **convert_ui.py**: UI 轉換工具,將 `.ui` 檔案轉換為 Python 程式碼
- **.claude/commands/**: Claude 自訂命令
  - **do-git-commit.md**: Git 提交自動化命令
  - **do-write-claude-readme-md.md**: 專案文件生成命令

### 文件責任說明

| 目標 | 參考檔案 | 操作方式 |
|------|---------|---------|
| 修改 UI 介面 | `ui/main_window.ui` | 使用 Qt Designer 編輯後執行 `convert_ui.py` 轉換 |
| 調整業務邏輯 | `src/main_window.py` | 直接編輯 Python 程式碼 |
| 新增/更新套件 | `pyproject.toml` | 使用 `uv add <套件名稱>` 或手動編輯 |
| 理解系統架構 | 本文件的「專案架構說明」章節 | 閱讀並參考程式碼 |
| 查詢開發流程 | 本文件的「工作流程」章節 | 遵循標準開發流程 |

---

## 2. 技術棧

### Frontend
- **UI 框架**: PySide6 >= 6.10.1 (Qt for Python)
- **UI 設計工具**: Qt Designer (pyside6-designer)
- **異步整合**: qasync >= 0.27.1

### Backend
- **語言**: Python >= 3.14
- **AI 整合**: Claude Agent SDK >= 0.1.18
- **異步支援**: asyncio + qasync

### 開發工具
- **套件管理**: uv (現代 Python 套件管理器)
- **版本控制**: Git

---

## 3. 快速開始

### 環境需求
- Python 3.14+
- uv 套件管理器
- Windows 10+ (主要開發環境)

### 安裝步驟
```bash
# 1. 克隆專案
git clone <repository-url>
cd PySide6Lab

# 2. 安裝依賴
uv sync

# 3. 啟動應用程式
uv run python main.py
```

### 最小可運行範例
```bash
# 直接執行主程式
uv run python main.py
```

---

## 4. 專案架構說明

### 目錄結構
```
PySide6Lab/
├── .claude/
│   └── commands/           # Claude 自訂命令
│       ├── do-git-commit.md
│       └── do-write-claude-readme-md.md
├── .vscode/
│   └── launch.json         # VSCode 除錯配置
├── src/
│   ├── main_window.py      # 主視窗業務邏輯
│   └── main_window_ui.py   # UI 程式碼 (自動生成,勿手動修改)
├── ui/
│   └── main_window.ui      # Qt Designer 設計檔
├── main.py                 # 應用程式入口
├── convert_ui.py           # UI 轉換工具
├── pyproject.toml          # 專案配置
├── uv.lock                 # 依賴鎖定檔 (自動生成)
├── CLAUDE.md               # 本文件
└── README.md               # 專案說明
```

### 模組關係
```
main.py
  ├── 初始化 QApplication
  ├── 設定 qasync 事件循環 (整合 Qt 與 asyncio)
  └── 建立並顯示 MainWindow
        ↓
src/main_window.py (MainWindow)
  ├── 繼承 QMainWindow + 混入 Ui_MainWindow
  ├── 初始化 ClaudeSDKClient (持久化會話)
  ├── on_send_clicked() → 觸發異步任務
  ├── process_query() → 發送查詢給 Claude SDK
  ├── process_response() → 串流接收 Claude 回應
  └── display_message() → 顯示訊息於 UI
        ↓
src/main_window_ui.py (Ui_MainWindow)
  └── 定義 UI 元件 (由 Qt Designer 生成,勿手動修改)
```

### 資料流向

#### 用戶查詢流程
```
1. 用戶輸入文字於 inputText 並點擊 btnSend
   ↓
2. on_send_clicked() → 建立異步任務 _process_and_display()
   ↓
3. process_query() → 發送查詢給 Claude SDK
   ├── _ensure_client_connected() 確保 client 已連接
   ├── client.query(prompt) 發送查詢
   └── display_message('You', ...) 顯示用戶訊息
   ↓
4. process_response() → 串流接收 Claude 回應
   ├── 迭代 client.receive_response()
   ├── 解析 AssistantMessage 中的 TextBlock
   └── display_message('Claude', ...) 即時顯示回應
   ↓
5. resultText 顯示完整對話紀錄
```

#### Claude SDK 連接管理
- **初始化**: `MainWindow.__init__()` 建立 `ClaudeSDKClient` 實例
- **延遲連接**: `_ensure_client_connected()` 首次查詢時才連接
- **持久化會話**: 所有對話共用同一 client 實例,保留上下文
- **資源清理**: `closeEvent()` → `_cleanup_and_exit()` 斷開連接並退出

---

## 5. 開發規範

### 編碼風格
- **縮排**: 4 空格 (PEP 8)
- **編碼**: UTF-8
- **命名慣例**:
  - 類別: `PascalCase` (例: `MainWindow`)
  - 函式/變數: `snake_case` (例: `process_query`)
  - 私有方法: 前綴 `_` (例: `_ensure_client_connected`)
  - 異步方法: `async def` 聲明
- **註解**: 繁體中文,說明「為什麼」而非「做什麼」

### 專案特定最佳實踐

#### 1. UI 與邏輯分離
- **UI 定義**: 使用 Qt Designer 編輯 `.ui` 檔案
- **業務邏輯**: 在 `.py` 檔案中實作
- **自動生成檔案**: 永不直接修改 `*_ui.py` 檔案

#### 2. 異步操作規範
- **I/O 操作**: 一律使用 `async/await`
- **UI 事件處理**: 創建 `asyncio.create_task()` 避免阻塞
- **主執行緒**: 禁止執行阻塞操作

#### 3. 錯誤處理
- **結構**: 使用 `try/except/finally`
- **日誌**: 使用 `logging.exception()` 記錄例外
- **用戶提示**: 透過 `display_message('System', ...)` 顯示錯誤

#### 4. 資源管理
- **長期資源**: 在 `__init__()` 初始化 (例: Claude client)
- **清理資源**: 在 `closeEvent()` 中實作清理邏輯
- **狀態恢復**: 使用 `finally` 確保 UI 狀態恢復 (例: 重新啟用按鈕)

### 檔案組織規則
- **新增 UI 元件**: Qt Designer 編輯 `ui/main_window.ui` → 執行 `convert_ui.py`
- **新增功能模組**: 在 `src/` 目錄建立新檔案
- **新增自訂命令**: 在 `.claude/commands/` 建立 `.md` 檔案

---

## 6. 上下文資訊

### 設計決策

#### 為何選擇 PySide6?
- **官方支援**: Qt 官方維護的 Python 綁定,穩定可靠
- **跨平台**: 支援 Windows/macOS/Linux
- **豐富元件**: 完整的桌面應用開發工具鏈
- **商業友善**: LGPL 授權,可用於商業專案

#### 為何使用 qasync?
- **整合需求**: Qt 事件循環與 asyncio 事件循環衝突
- **異步支援**: 使 Qt 應用可使用 `async/await` 語法
- **Claude SDK 需求**: Claude Agent SDK 基於 asyncio

#### 為何使用 uv?
- **速度**: 比 pip/poetry 快 10-100 倍
- **可靠性**: Rust 編寫,依賴解析更準確
- **簡潔**: 單一工具處理虛擬環境與套件管理

#### 為何持久化 ClaudeSDKClient?
- **上下文保留**: 支援連續對話,Claude 記住歷史
- **連接成本**: 避免每次查詢重新連接
- **用戶體驗**: 自然的對話流程

### 已知問題
- **Windows 專屬**: `convert_ui.py` 使用 `.exe` 路徑,Linux/macOS 需調整
- **Git Bash 限制**: Windows 下無法執行 `.venv\Scripts\*.exe`,需使用 PowerShell/CMD
- **資源清理警告**: 應用退出時可能出現 `anyio cancel scope` 警告 (無害,已忽略)

### 技術債務
- **UI 轉換自動化**: 考慮整合 pre-commit hook 自動轉換 `.ui` 檔案
- **日誌配置**: 目前日誌僅輸出到控制台,未持久化
- **錯誤提示**: System 訊息顯示於對話區域,考慮獨立錯誤提示區域
- **測試覆蓋**: 尚無單元測試與整合測試

---

## 7. 工作流程

### 常見任務

#### 新增 UI 功能
1. 使用 Qt Designer 開啟 `ui/main_window.ui`
2. 編輯 UI 元件 (拖放、設定屬性)
3. 執行 `uv run python convert_ui.py` 轉換為 Python 程式碼
4. 在 `src/main_window.py` 中連接信號與槽

#### 修復 Bug
1. 複現問題並記錄錯誤日誌
2. 使用 VSCode Debugger (`F5`) 設置斷點
3. 修改相關程式碼
4. 測試驗證修復

#### 重構程式碼
1. 確保現有功能正常運作
2. 進行小步驟重構 (一次一個改動)
3. 每次重構後測試驗證
4. 提交前完整測試所有功能

### 測試策略
- **手動測試**: 執行應用並測試所有 UI 互動
- **異常測試**: 測試網路斷線、無效輸入等異常情況
- **資源清理測試**: 驗證視窗關閉時資源正確釋放

### 開發命令

#### 啟動應用
```bash
uv run python main.py
```

#### 安裝/更新依賴
```bash
# 同步依賴
uv sync

# 新增依賴
uv add <package-name>

# 更新依賴鎖定檔
uv lock
```

#### UI 轉換
```bash
# 方法 1: 使用轉換腳本 (推薦)
uv run python convert_ui.py

# 方法 2: 直接呼叫 pyside6-uic (需在 PowerShell/CMD 執行)
.venv\Scripts\pyside6-uic.exe ui/main_window.ui -o src/main_window_ui.py
```

#### 除錯
- **VSCode**: 按 `F5` 啟動除錯器 (使用 `.vscode/launch.json` 配置)
- **日誌**: 查看控制台輸出,日誌格式為 `[時間] [級別] 訊息`

---

## 8. 依賴關係

### 關鍵套件

#### PySide6 (>= 6.10.1)
- **用途**: Qt 6 的 Python 綁定,提供 GUI 框架
- **版本原因**: 6.10.1 修復重要 bug 並改進 Python 3.14 兼容性
- **核心元件**:
  - `QApplication`: 應用程式主控制器
  - `QMainWindow`: 主視窗基類
  - `pyside6-designer`: UI 視覺化設計工具
  - `pyside6-uic`: UI 檔案轉換工具

#### claude-agent-sdk (>= 0.1.18)
- **用途**: 與 Claude AI 進行異步對話
- **版本原因**: 0.1.18 支援串流回應與會話管理
- **核心類別**:
  - `ClaudeSDKClient`: 主要客戶端
  - `AssistantMessage`: Claude 回應訊息
  - `TextBlock`: 文字內容區塊

#### qasync (>= 0.27.1)
- **用途**: 整合 Qt 事件循環與 asyncio
- **版本原因**: 0.27.1 穩定支援 Python 3.14
- **核心元件**:
  - `QEventLoop`: 替代標準 asyncio 事件循環

### 版本限制
- **Python >= 3.14**: 使用最新語言特性 (如 type hints 改進)
- **PySide6 >= 6.10.1**: 避免舊版本的 Windows 相容性問題
- **claude-agent-sdk >= 0.1.18**: 需要串流 API 支援

### 套件替代方案
- **PySide6 → PyQt6**: 功能相似但授權為 GPL (商業使用需付費)
- **qasync → asyncqt**: 功能類似但維護較不活躍
- **uv → poetry/pip**: uv 更快但如有相容性問題可降級使用

---

## 9. 特殊配置

### 環境變數
目前專案不依賴環境變數。未來若需要可新增 `.env` 檔案。

### 配置檔案

#### pyproject.toml
- **作用**: 定義專案元資料、依賴、Python 版本需求
- **關鍵設定**:
  ```toml
  [project]
  requires-python = ">=3.14"  # Python 版本限制
  dependencies = [...]         # 執行時依賴
  ```

#### .vscode/launch.json
- **作用**: VSCode 除錯器配置
- **關鍵設定**:
  ```json
  "python": "${workspaceFolder}/.venv/Scripts/python.exe"  # 虛擬環境 Python
  "program": "main.py"                                      # 入口檔案
  ```

#### uv.lock
- **作用**: 鎖定依賴版本,確保可重現建置
- **維護**: 由 `uv lock` 自動生成,不應手動編輯

---

## 10. 功能特性

### 主要功能
- **Claude AI 對話介面**: 透過圖形化介面與 Claude 互動
- **連續對話支援**: 保留對話歷史,支援上下文追問
- **即時回應顯示**: 串流顯示 Claude 回應,無需等待完整回應
- **異步處理**: UI 不阻塞,可在等待回應時繼續操作
- **對話紀錄**: 顯示對話輪次 (Turn) 與訊息來源標識

### 使用案例
1. **AI 輔助開發**: 在開發過程中即時詢問 Claude 技術問題
2. **文件生成**: 要求 Claude 撰寫技術文件或註解
3. **程式碼審查**: 貼上程式碼片段請 Claude 分析
4. **學習工具**: 與 Claude 對話學習新技術

---

## 11. 部署指南

### 生產環境配置
目前為開發階段,尚無生產環境配置。

### 部署流程
1. 確保目標環境已安裝 Python 3.14+
2. 克隆專案並執行 `uv sync`
3. 執行 `uv run python main.py` 啟動應用

### 疑難排解

#### 問題: `pyside6-uic.exe` 無法執行
- **原因**: Git Bash 不支援 Windows `.exe` 執行
- **解決**: 改用 PowerShell 或 CMD 執行

#### 問題: Claude SDK 連接失敗
- **原因**: 網路問題或 API 配置錯誤
- **解決**: 檢查網路連接,查看錯誤日誌詳細資訊

#### 問題: 應用退出時出現警告
- **原因**: asyncio 清理時的正常行為
- **解決**: 警告已被忽略,可安全忽略

#### 問題: UI 更新後介面未改變
- **原因**: 忘記執行 `convert_ui.py` 轉換
- **解決**: 執行 `uv run python convert_ui.py` 重新轉換

---

## MVP 原則提醒

本專案遵循 MVP 原則:
- **避免過度工程**: 僅實作核心對話功能
- **避免過度設計**: UI 保持簡潔實用
- **聚焦核心價值**: Claude AI 對話體驗

---

**文件版本**: 2.0
**最後更新**: 2026-01-09
