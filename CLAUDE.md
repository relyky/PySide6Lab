# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 專案概述

這是一個使用 PySide6 (Qt for Python) 開發的桌面應用程式專案，使用 Qt Designer 的 UI 檔案 (.ui) 進行介面設計。

## 環境設定

- **Python 版本**: 3.14
- **依賴管理**: 使用 `uv` 作為套件管理工具
- **虛擬環境**: `.venv` 目錄
- **主要依賴**: PySide6 >= 6.10.1

## 常用指令

### 執行應用程式
```bash
uv run python main.py
```

### 安裝依賴
```bash
uv sync
```

### 更新依賴
```bash
uv lock
```

## 架構說明

### UI 設計模式
專案採用 **動態載入 UI 檔案** 的方式，使用 `QUiLoader` 在執行時載入 `.ui` 檔案，而非編譯成 Python 程式碼。

#### 主要元件
- `main.py`: 應用程式入口點和主視窗類別
- `main_window.ui`: Qt Designer 設計的主視窗介面檔案

#### UI 載入流程
1. `MainWindow` 類別繼承 `QMainWindow`
2. 在 `__init__()` 中使用 `QUiLoader` 載入 `.ui` 檔案
3. 載入的 UI 物件儲存在 `self.ui` 屬性中
4. 透過 `main_window.ui.show()` 顯示視窗

### UI 元件參考
在 `main_window.ui` 中定義的主要元件：
- `resultText` (QPlainTextEdit): 唯讀的結果顯示區域
- `inputText` (QPlainTextEdit): 使用者輸入區域
- `btnSend` (QPushButton): 送出按鈕

## 開發注意事項

### 修改 UI
1. 使用 Qt Designer 開啟 `main_window.ui` 檔案進行視覺化編輯
2. 修改後直接執行程式即可看到變更（無需編譯）

### 存取 UI 元件
由於使用動態載入，存取 UI 元件需透過 `self.ui` 物件：
```python
# 正確方式
self.ui.btnSend.clicked.connect(self.on_send_clicked)
text = self.ui.inputText.toPlainText()
```

### 信號與槽連接
應在 `MainWindow.__init__()` 中連接信號與槽，確保 UI 載入後再進行綁定。
