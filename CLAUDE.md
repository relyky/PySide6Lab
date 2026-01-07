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
- `main_window.ui`: Qt Designer 設計檔
- `main_window_ui.py`: 由 .ui 檔編譯產生的 Python 程式碼

### UI 設計模式
使用 Qt Designer 編輯 `main_window.ui`，透過 `pyside6-uic` 編譯為 Python 程式碼後匯入使用。

### 異步支援
使用 `qasync` 整合 Qt 事件循環與 asyncio，支援在 Qt 應用中執行異步操作。
