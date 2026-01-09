# Change: 新增檔案上傳功能

## Why
目前應用僅支援手動輸入文字與 Claude 對話,當使用者需要分析 CSV、JSON、Markdown 等文字檔案時,必須手動複製貼上內容,操作繁瑣且容易遺漏格式資訊。新增檔案上傳功能可直接讀取檔案並送交 AI 分析,提升使用體驗與效率。

## What Changes
- 在主視窗送出按鈕左側新增「上傳檔案」按鈕
- 支援 CSV、JSON、Markdown 三種文字檔案格式
- 檔案大小限制為 1 MB,超過時顯示錯誤提示
- 上傳後自動讀取檔案內容,附加檔案資訊標註(檔名、類型、大小)後直接送給 Claude 分析
- 上傳過程中禁用送出按鈕,防止重複操作

## Impact
- 影響的規格: `specs/file-upload/spec.md` (新增)
- 影響的程式碼:
  - `ui/main_window.ui` - 新增檔案上傳按鈕 UI 元件
  - `src/main_window.py` - 實作檔案選擇、讀取、驗證與發送邏輯
  - `src/main_window_ui.py` - 自動生成的 UI 程式碼(透過 convert_ui.py 更新)
