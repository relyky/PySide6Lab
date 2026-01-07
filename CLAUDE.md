# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 專案概述

使用 PySide6 開發的桌面應用程式，整合 Claude Agent SDK，支援異步操作。使用 Qt Designer 設計介面。

## 環境設定

- **Python 版本**: 3.14
- **套件管理**: `uv`
- **主要依賴**:
  - PySide6 >= 6.10.1
  - claude-agent-sdk >= 0.1.18
  - qasync >= 0.27.1

## 常用指令

執行應用程式：`uv run python main.py`
安裝依賴：`uv sync`
更新依賴：`uv lock`

## 架構說明

### 檔案結構
- `main.py`: 應用程式入口與主視窗邏輯
- `main_window.py`: 主視窗類別定義
- `main_window.ui`: Qt Designer 設計檔
- `main_window_ui.py`: 由 .ui 檔編譯產生的 Python 程式碼

### UI 設計流程
1. 使用 Qt Designer (`pyside6-designer`) 編輯 `main_window.ui`
2. 修改後需手動轉換為 Python 程式碼

UI 轉換指令（需在 PowerShell 或 CMD 執行）：
透過 Python 腳本執行全部 ui 檔轉換
```
uv run convert_ui.py
```
或直接呼叫工具一個一個轉換
```
.venv\Scripts\pyside6-uic.exe main_window.ui -o main_window_ui.py
```

注意：Windows 環境下 Git Bash 可能無法正確執行 `.exe` 檔案，建議使用 PowerShell 或 CMD。

### 異步支援
使用 `qasync` 整合 Qt 事件循環與 asyncio，支援在 Qt 應用中執行異步操作。

### Claude Agent SDK 整合

#### 連續對話模式
應用程式使用 `ClaudeSDKClient` 實現連續對話功能：
- 在 `MainWindow.__init__()` 中初始化持久的 `ClaudeSDKClient` 實例
- Claude 會記住整個對話歷史，支援追問和延續話題
- 使用 `ensure_client_connected()` 確保連接只在第一次使用時建立
- 視窗關閉時自動清理資源（透過 `closeEvent()` 調用 `cleanup()`）

#### 主要方法
- `ensure_client_connected()`: 確保 client 已連接
- `process_message(prompt)`: 發送訊息並接收 Claude 回應
- `cleanup()`: 斷開 client 連接並清理資源
- `closeEvent(event)`: 視窗關閉時自動清理
