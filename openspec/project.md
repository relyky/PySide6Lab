# Project Context

## Purpose
PySide6Lab 是一個實驗性桌面應用專案,提供圖形化介面與 Claude AI 進行對話互動。

**核心目標:**
- 展示 PySide6 (Qt for Python) 與 Claude Agent SDK 的整合
- 提供即時串流對話體驗,支援連續對話與上下文保留
- 作為異步 GUI 應用的參考實作 (Qt 事件循環 + asyncio)

**使用案例:**
- AI 輔助開發:即時詢問技術問題
- 程式碼審查與文件生成
- Python/Qt 技術學習工具

## Tech Stack

### Frontend
- **PySide6 >= 6.10.1** - Qt 6 官方 Python 綁定,提供跨平台 GUI 框架
- **Qt Designer (pyside6-designer)** - 視覺化 UI 設計工具
- **qasync >= 0.27.1** - 整合 Qt 與 asyncio 事件循環

### Backend
- **Python >= 3.14** - 主要程式語言
- **Claude Agent SDK >= 0.1.18** - 與 Claude AI 異步通訊,支援串流回應
- **asyncio** - 異步 I/O 支援

### Development Tools
- **uv** - 現代 Python 套件管理器 (快速、可靠)
- **Git** - 版本控制
- **VSCode** - 主要開發環境

## Project Conventions

### Code Style
- **縮排**: 4 空格 (遵循 PEP 8)
- **編碼**: UTF-8 (所有檔案)
- **命名慣例**:
  - 類別: `PascalCase` (例: `MainWindow`)
  - 函式/變數: `snake_case` (例: `process_query`)
  - 私有方法: 前綴 `_` (例: `_ensure_client_connected`)
  - 異步方法: 使用 `async def` 聲明
- **註解語言**: 繁體中文,說明「為什麼」而非「做什麼」
- **文件語言**: 繁體中文 (zh-TW)

### Architecture Patterns

**UI 與邏輯分離**:
- UI 定義: 使用 Qt Designer 編輯 `.ui` 檔案
- 業務邏輯: 在 `.py` 檔案實作
- 自動生成檔案 (`*_ui.py`): 永不手動修改

**異步架構**:
- Qt 主執行緒 + qasync 事件循環整合
- 所有 I/O 操作使用 `async/await`
- UI 事件處理透過 `asyncio.create_task()` 避免阻塞

**資源管理**:
- 長期資源 (如 Claude client) 在 `__init__()` 初始化
- 清理邏輯在 `closeEvent()` 實作
- 使用 `try/except/finally` 確保狀態恢復

**錯誤處理**:
- 使用 `logging.exception()` 記錄例外
- 透過 `display_message('System', ...)` 向用戶顯示錯誤
- 所有異步操作包裹在 try/except 區塊

### Testing Strategy
- **目前狀態**: 尚無自動化測試 (技術債務)
- **測試方法**: 手動測試 UI 互動與異常情況
- **測試重點**:
  - UI 互動正確性
  - 異常處理 (網路斷線、無效輸入)
  - 資源清理 (視窗關閉時)

### Git Workflow
- **主分支**: `master`
- **提交訊息**: 繁體中文,簡潔描述變更原因
- **提交慣例**: 包含 `Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>`
- **檔案組織**:
  - `src/` - Python 業務邏輯
  - `ui/` - Qt Designer UI 定義檔
  - `.claude/commands/` - Claude 自訂命令
  - `openspec/` - 變更提案與規格文件

## Domain Context

**Qt 事件循環整合**:
- Qt 與 asyncio 預設事件循環衝突,需透過 qasync 整合
- 所有異步操作須在 qasync.QEventLoop 上執行
- UI 更新必須在主執行緒進行

**Claude SDK 會話管理**:
- Client 實例在應用生命週期內持久化
- 延遲連接策略:首次查詢時才建立連接
- 串流回應:透過 `client.receive_response()` 迭代接收

**UI 轉換流程**:
- `.ui` 檔案 (XML) → `pyside6-uic` → Python 程式碼
- 轉換透過 `convert_ui.py` 自動化
- Windows 限制:需在 PowerShell/CMD 執行 (Git Bash 不支援 .exe)

## Important Constraints

**MVP 原則 (來自全域 CLAUDE.md)**:
- **避免過度工程**: 僅實作核心對話功能
- **避免過度設計**: UI 保持簡潔實用
- **聚焦核心價值**: Claude AI 對話體驗

**平台限制**:
- 主要開發環境: Windows 10+
- `convert_ui.py` 使用 Windows 路徑,需調整以支援 Linux/macOS

**Python 版本**:
- 嚴格要求 Python >= 3.14 (使用最新語言特性)

**已知問題**:
- 應用退出時可能出現 `anyio cancel scope` 警告 (無害,已忽略)
- Git Bash 無法執行 `.venv\Scripts\*.exe`

## External Dependencies

**Claude Agent SDK**:
- 連接 Claude AI 後端服務
- 需要網路連接
- 基於異步通訊協定

**PySide6 工具鏈**:
- `pyside6-designer` - UI 設計工具 (獨立應用)
- `pyside6-uic` - UI 檔案轉換工具
- Qt 6 框架底層依賴

**uv 套件管理器**:
- 管理虛擬環境與依賴
- 依賴鎖定檔: `uv.lock` (自動生成,勿手動編輯)
