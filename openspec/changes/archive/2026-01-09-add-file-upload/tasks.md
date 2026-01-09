# Implementation Tasks

## 1. UI 設計與整合
- [x] 1.1 使用 Qt Designer 開啟 `ui/main_window.ui`,在 horizontalLayout 中送出按鈕左側新增 QPushButton (名稱: btnUpload, 文字: "上傳檔案")
- [x] 1.2 執行 `uv run python convert_ui.py` 轉換 UI 檔案為 Python 程式碼

## 2. 檔案上傳邏輯實作
- [x] 2.1 在 `MainWindow.__init__()` 連接 btnUpload 的 clicked 信號到 `on_upload_clicked` 槽函式
- [x] 2.2 實作 `on_upload_clicked()` 方法,使用 QFileDialog 開啟檔案選擇對話框(過濾器: "*.csv *.json *.md")
- [x] 2.3 實作 `_validate_file(file_path: str) -> bool` 方法,驗證檔案大小(≤ 1 MB)與副檔名(csv/json/md)
- [x] 2.4 實作 `_read_file_content(file_path: str) -> str` 方法,讀取檔案內容(UTF-8 編碼),處理讀取錯誤
- [x] 2.5 實作 `_format_file_message(file_path: str, content: str) -> str` 方法,產生包含檔案資訊標註的訊息格式

## 3. 異步處理整合
- [x] 3.1 修改 `on_upload_clicked()` 為同步方法,內部呼叫 `asyncio.create_task(self._process_uploaded_file(file_path))`
- [x] 3.2 實作 `async _process_uploaded_file(file_path: str)` 方法,處理檔案讀取、驗證、格式化並呼叫 `process_query()` 與 `process_response()`
- [x] 3.3 在檔案處理期間禁用 btnUpload 與 btnSend,完成後重新啟用

## 4. 錯誤處理與使用者回饋
- [x] 4.1 檔案過大時透過 `display_message('System', ...)` 顯示錯誤訊息
- [x] 4.2 檔案格式不符時顯示支援的格式提示
- [x] 4.3 檔案讀取失敗(編碼錯誤、權限問題)時顯示友善錯誤訊息
- [x] 4.4 使用 try/except/finally 確保按鈕狀態恢復

## 5. 測試與驗證
- [x] 5.1 測試上傳 CSV 檔案(< 1 MB),驗證格式化訊息正確且 Claude 能分析
- [x] 5.2 測試上傳 JSON 檔案,驗證內容保留完整
- [x] 5.3 測試上傳 Markdown 檔案,驗證格式標記保留
- [x] 5.4 測試上傳超過 1 MB 檔案,驗證錯誤提示顯示
- [x] 5.5 測試上傳不支援格式(如 .txt),驗證格式過濾生效
- [x] 5.6 測試上傳非 UTF-8 編碼檔案,驗證錯誤處理
- [x] 5.7 測試上傳過程中按鈕禁用狀態
