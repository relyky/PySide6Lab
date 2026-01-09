# file-upload Specification

## Purpose
TBD - created by archiving change add-file-upload. Update Purpose after archive.
## Requirements
### Requirement: File Upload Button
應用 SHALL 在主視窗提供檔案上傳按鈕,位於送出按鈕左側。

#### Scenario: 上傳按鈕顯示
- **GIVEN** 應用啟動
- **WHEN** 使用者查看主視窗
- **THEN** 顯示「上傳檔案」按鈕於送出按鈕左側

#### Scenario: 上傳按鈕點擊
- **GIVEN** 應用正常運作
- **WHEN** 使用者點擊「上傳檔案」按鈕
- **THEN** 開啟檔案選擇對話框,過濾器顯示 "Text Files (*.csv *.json *.md)"

### Requirement: Supported File Formats
應用 SHALL 僅接受 CSV、JSON、Markdown 三種文字檔案格式。

#### Scenario: 選擇支援格式檔案
- **GIVEN** 檔案選擇對話框已開啟
- **WHEN** 使用者選擇 .csv、.json 或 .md 檔案
- **THEN** 系統接受檔案並進行讀取

#### Scenario: 選擇不支援格式檔案
- **GIVEN** 檔案選擇對話框已開啟
- **WHEN** 使用者嘗試選擇其他格式檔案(如 .txt、.pdf)
- **THEN** 檔案選擇器不顯示該檔案(因過濾器限制)

### Requirement: File Size Validation
應用 SHALL 拒絕大於 1 MB 的檔案,並顯示錯誤訊息。

#### Scenario: 上傳符合大小限制的檔案
- **GIVEN** 使用者選擇一個 500 KB 的 CSV 檔案
- **WHEN** 系統驗證檔案大小
- **THEN** 檔案通過驗證並繼續處理

#### Scenario: 上傳超過大小限制的檔案
- **GIVEN** 使用者選擇一個 2 MB 的 JSON 檔案
- **WHEN** 系統驗證檔案大小
- **THEN** 顯示錯誤訊息「檔案大小超過 1 MB 限制」於對話區域(System 訊息)

### Requirement: File Content Reading
應用 SHALL 使用 UTF-8 編碼讀取檔案內容。

#### Scenario: 讀取 UTF-8 編碼檔案
- **GIVEN** 使用者選擇一個 UTF-8 編碼的 Markdown 檔案
- **WHEN** 系統讀取檔案
- **THEN** 成功讀取完整內容,保留所有字元(包含中文、符號)

#### Scenario: 讀取非 UTF-8 編碼檔案
- **GIVEN** 使用者選擇一個 Big5 編碼的 CSV 檔案
- **WHEN** 系統嘗試讀取檔案
- **THEN** 顯示錯誤訊息「檔案編碼錯誤,請確保檔案為 UTF-8 編碼」

### Requirement: File Content Formatting
應用 SHALL 在檔案內容前附加資訊標註(檔名、類型、大小)後送給 Claude 分析。

#### Scenario: 格式化檔案訊息
- **GIVEN** 使用者上傳檔案 "sales_data.csv" (245 KB)
- **WHEN** 系統格式化訊息
- **THEN** 訊息格式為:
```
📎 檔案上傳
- 檔名: sales_data.csv
- 類型: CSV
- 大小: 245 KB

---
[檔案內容]
```

#### Scenario: 直接送給 Claude 分析
- **GIVEN** 檔案內容已格式化
- **WHEN** 系統處理上傳
- **THEN** 自動呼叫 `process_query()` 與 `process_response()`,不經過輸入框編輯

### Requirement: UI State Management
應用 SHALL 在檔案處理期間禁用上傳與送出按鈕。

#### Scenario: 處理中禁用按鈕
- **GIVEN** 使用者上傳檔案
- **WHEN** 系統開始讀取與發送檔案內容
- **THEN** 上傳檔案與送出按鈕變為禁用狀態

#### Scenario: 處理完成恢復按鈕
- **GIVEN** 檔案處理中(禁用狀態)
- **WHEN** Claude 回應完成或發生錯誤
- **THEN** 上傳檔案與送出按鈕恢復為啟用狀態

### Requirement: Error Handling
應用 SHALL 對檔案讀取錯誤提供友善的錯誤訊息。

#### Scenario: 檔案權限錯誤
- **GIVEN** 使用者選擇一個無讀取權限的檔案
- **WHEN** 系統嘗試讀取
- **THEN** 顯示「無法讀取檔案,請檢查檔案權限」於對話區域

#### Scenario: 檔案不存在錯誤
- **GIVEN** 使用者選擇檔案後,檔案在讀取前被刪除
- **WHEN** 系統嘗試讀取
- **THEN** 顯示「檔案不存在」於對話區域

#### Scenario: 錯誤後按鈕狀態恢復
- **GIVEN** 上傳過程中發生任何錯誤
- **WHEN** 錯誤訊息顯示後
- **THEN** 上傳檔案與送出按鈕恢復為啟用狀態(透過 finally 區塊確保)

