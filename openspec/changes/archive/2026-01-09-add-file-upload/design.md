# Design: 檔案上傳功能

## Context
現有應用僅支援文字輸入框與 Claude 對話。使用者需要分析檔案內容時,必須手動開啟檔案、複製內容、貼上到輸入框,過程繁瑣。本功能新增檔案上傳按鈕,直接讀取檔案並送交 AI 分析,提升便利性。

**關鍵限制:**
- 應用基於 PySide6 + qasync 異步架構
- UI 與業務邏輯分離(Qt Designer 編輯 .ui → convert_ui.py 轉換)
- Claude SDK 透過 `client.query()` 接收文字訊息

**利害關係人:**
- 使用者:需要快速分析 CSV/JSON/Markdown 檔案
- 開發者:需維護簡潔的 UI 與異步處理邏輯

## Goals / Non-Goals

**Goals:**
- 支援 CSV、JSON、Markdown 三種常見文字檔案格式
- 檔案內容自動附加資訊標註(檔名、類型、大小)後送給 Claude
- 限制檔案大小為 1 MB,防止記憶體溢出或 API 超載
- 提供友善的錯誤提示(檔案過大、格式不符、讀取失敗)
- 上傳過程中禁用按鈕,防止重複操作

**Non-Goals:**
- 不支援二進位檔案(圖片、PDF、Office 文件)
- 不支援多檔案同時上傳
- 不支援拖放(Drag & Drop)上傳
- 不持久化上傳歷史記錄
- 不支援檔案預覽功能

## Decisions

### 1. UI 配置
**決策:** 將上傳按鈕放置於送出按鈕左側(horizontalLayout)

**理由:**
- 符合使用者習慣(輔助功能通常位於主要操作按鈕旁)
- 避免破壞現有垂直佈局(VBoxLayout)結構
- 水平佈局有 spacer,可自然分隔按鈕與輸入框

**替代方案:**
- 放置於輸入框上方:佔用過多垂直空間,壓縮對話顯示區域
- 整合為送出按鈕的選單項:增加操作步驟,不符合快速上傳需求

### 2. 檔案處理流程
**決策:** 上傳後直接送給 Claude,不經過輸入框編輯

**理由:**
- 使用者已明確選擇檔案,預期立即分析
- 避免大型檔案內容(如千行 CSV)塞滿輸入框影響 UI 回應
- 簡化操作流程,一鍵完成上傳與分析

**替代方案:**
- 附加到輸入框:適合小型摘錄,但對大檔案體驗差
- 替換輸入框內容:可能誤刪使用者草稿

### 3. 檔案大小限制
**決策:** 1 MB 硬性限制

**理由:**
- Claude API 訊息長度限制(約 200K tokens,1 MB 文字接近上限)
- 防止前端記憶體溢出(Qt PlainTextEdit 顯示大型文字效能差)
- 1 MB 足以容納大多數分析用途的文字檔案

**實作細節:**
```python
MAX_FILE_SIZE = 1 * 1024 * 1024  # 1 MB in bytes
if os.path.getsize(file_path) > MAX_FILE_SIZE:
    raise ValueError("檔案大小超過 1 MB 限制")
```

### 4. 檔案編碼處理
**決策:** 僅支援 UTF-8 編碼,讀取失敗時顯示錯誤

**理由:**
- UTF-8 為現代文字檔案標準,覆蓋絕大多數使用情境
- 自動編碼偵測(如 chardet)增加依賴與複雜度,違反 MVP 原則
- 錯誤訊息可引導使用者轉換編碼

**實作細節:**
```python
try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
except UnicodeDecodeError:
    raise ValueError("檔案編碼錯誤,請確保檔案為 UTF-8 編碼")
```

### 5. 檔案資訊標註格式
**決策:** 使用 Markdown 格式包裹檔案內容

**格式範例:**
```markdown
📎 檔案上傳
- 檔名: data.csv
- 類型: CSV
- 大小: 245 KB

---
[檔案內容]
```

**理由:**
- Markdown 格式清晰,Claude 能正確解析
- 分隔線(---)明確區分元資料與內容
- 提供檔案上下文,幫助 AI 理解內容性質

### 6. 異步處理策略
**決策:** 檔案讀取在同步方法中完成,僅 Claude 查詢部分異步處理

**理由:**
- 檔案讀取為本地 I/O,速度快(< 100ms),同步讀取不阻塞 UI
- 異步檔案讀取(aiofiles)增加依賴,收益有限
- Claude API 呼叫為網路 I/O,必須異步避免 UI 凍結

**實作流程:**
```
on_upload_clicked() (同步)
  → 開啟檔案對話框
  → 驗證檔案大小/格式
  → 讀取檔案內容
  → asyncio.create_task(_process_uploaded_file())

_process_uploaded_file() (異步)
  → 格式化訊息
  → process_query() (異步)
  → process_response() (異步)
```

## Risks / Trade-offs

### 風險 1: 檔案過大導致 API 拒絕
**緩解:** 1 MB 硬性限制,低於 Claude API 訊息上限

### 風險 2: 非 UTF-8 編碼檔案讀取失敗
**緩解:** 顯示友善錯誤訊息,建議使用者轉換編碼

### 風險 3: 惡意檔案內容注入 Prompt Injection
**緩解:** 目前版本不處理,依賴 Claude SDK 內建防護。未來若需強化,可在 `_format_file_message()` 中跳脫特殊字元。

### 取捨: 簡潔性 vs 功能性
- **選擇:** 優先簡潔實作,不支援多檔案、拖放、預覽
- **原因:** 符合 MVP 原則,避免過度工程
- **後續擴展:** 可在使用者回饋後逐步增強

## Migration Plan

**新增功能,無需遷移:**
- 無破壞性變更,現有文字輸入對話功能完全保留
- 使用者可選擇使用上傳按鈕或繼續手動輸入

**部署步驟:**
1. 使用 Qt Designer 修改 UI 並轉換
2. 實作 Python 檔案處理邏輯
3. 測試三種檔案格式與錯誤情境
4. 更新 README.md 說明檔案上傳功能

**回滾計畫:**
- 若發現嚴重 Bug,可移除 btnUpload 按鈕相關程式碼
- UI 檔案可透過 Git 回退到上一版本

## Open Questions

1. **未來是否支援更多格式(如 .txt、.log)?**
   - 目前聚焦三種結構化文字格式
   - 可根據使用者需求擴展

2. **是否需要顯示上傳進度條?**
   - 目前檔案限制 1 MB,讀取速度快,暫不需要
   - 若未來支援大檔案,可複用現有 progressBar

3. **是否需要記錄上傳歷史?**
   - 目前不實作,避免增加狀態管理複雜度
   - 可透過對話記錄(resultText)追溯已上傳檔案
