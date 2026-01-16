# UI Display Capability Specification

## ADDED Requirements

### Requirement: QMarkdownView Display Component
應用 SHALL 使用 QMarkdownView 元件顯示對話記錄,支援完整 Markdown 渲染。

#### Scenario: 元件類型正確
- **GIVEN** 應用啟動
- **WHEN** 檢查 resultText 元件類型
- **THEN** 元件為 MarkdownView 實例 (繼承自 QWebEngineView)

#### Scenario: 元件為唯讀
- **GIVEN** 應用啟動
- **WHEN** 使用者嘗試編輯對話記錄
- **THEN** 元件為唯讀,無法編輯 (Web 引擎不可編輯)

#### Scenario: Markdown 擴展已載入
- **GIVEN** 應用啟動
- **WHEN** 檢查 QMarkdownView 擴展配置
- **THEN** 已載入 tables, extra, fenced_code, codehilite 擴展

### Requirement: Native Markdown Rendering
應用 SHALL 使用 QMarkdownView 直接渲染 Markdown 格式,無需自訂轉換。

#### Scenario: 粗體格式渲染
- **GIVEN** Claude 回應包含 `**粗體文字**`
- **WHEN** 顯示訊息
- **THEN** 渲染為粗體,視覺效果符合標準 Markdown

#### Scenario: 斜體格式渲染
- **GIVEN** Claude 回應包含 `*斜體文字*`
- **WHEN** 顯示訊息
- **THEN** 渲染為斜體,視覺效果符合標準 Markdown

#### Scenario: 行內程式碼渲染
- **GIVEN** Claude 回應包含 `` `code` ``
- **WHEN** 顯示訊息
- **THEN** 渲染為等寬字體並有背景色

#### Scenario: 程式碼區塊渲染
- **GIVEN** Claude 回應包含:
  ````markdown
  ```python
  print("Hello")
  ```
  ````
- **WHEN** 顯示訊息
- **THEN** 渲染為程式碼區塊,使用等寬字體與背景色

#### Scenario: 標題渲染
- **GIVEN** Claude 回應包含 `# 標題一`, `## 標題二`, `### 標題三`
- **WHEN** 顯示訊息
- **THEN** 渲染為對應層級的標題樣式

#### Scenario: 列表渲染
- **GIVEN** Claude 回應包含:
  ```markdown
  - 項目 1
  - 項目 2
  - 項目 3
  ```
- **WHEN** 顯示訊息
- **THEN** 渲染為項目符號列表

### Requirement: Table Rendering
應用 SHALL 支援 Markdown 表格渲染。

#### Scenario: 基本表格渲染
- **GIVEN** Claude 回應包含:
  ```markdown
  | 標題 1 | 標題 2 |
  |--------|--------|
  | 內容 A | 內容 B |
  | 內容 C | 內容 D |
  ```
- **WHEN** 顯示訊息
- **THEN** 渲染為 HTML 表格,包含表頭與表格框線

#### Scenario: 表格對齊
- **GIVEN** 表格包含對齊語法 `|:---|:---:|---:|`
- **WHEN** 顯示訊息
- **THEN** 表格欄位依對齊語法顯示 (左對齊、置中、右對齊)

### Requirement: Clickable Links
應用 SHALL 支援點擊 Markdown 連結開啟於系統預設瀏覽器。

#### Scenario: 外部連結可點擊
- **GIVEN** Claude 回應包含 `[亞洲志遠科技](https://www.asiavista.com.tw)`
- **WHEN** 使用者點擊連結
- **THEN** 使用系統預設瀏覽器開啟 URL (新分頁)

#### Scenario: 連結策略為 OpenNewTab
- **GIVEN** QMarkdownView 已初始化
- **WHEN** 檢查連結策略
- **THEN** LinkMiddlewarePolicy 設定為 OpenNewTab

### Requirement: Syntax Highlighting
應用 SHALL 支援程式碼區塊語法高亮。

#### Scenario: Python 程式碼高亮
- **GIVEN** Claude 回應包含:
  ````markdown
  ```python
  def hello():
      print("Hello")
  ```
  ````
- **WHEN** 顯示訊息
- **THEN** 程式碼區塊使用語法高亮 (關鍵字、字串、函數名稱不同顏色)

#### Scenario: 其他語言支援
- **GIVEN** 程式碼區塊標註語言 (如 javascript, java, rust)
- **WHEN** 顯示訊息
- **THEN** 依語言特性高亮顯示

### Requirement: Markdown-formatted Conversation Headers
應用 SHALL 使用 Markdown 粗體格式顯示對話標題。

#### Scenario: You 標題格式
- **GIVEN** 使用者發送訊息
- **WHEN** 顯示標題
- **THEN** 標題為 `**[Turn X] 😀 You:**`,Markdown 粗體格式

#### Scenario: Claude 標題格式
- **GIVEN** Claude 回應訊息
- **WHEN** 顯示標題
- **THEN** 標題為 `**[Turn X] 💭 Claude:**`,Markdown 粗體格式

#### Scenario: System 標題格式
- **GIVEN** 系統顯示錯誤訊息
- **WHEN** 顯示標題
- **THEN** 標題為 `**[Turn X] 💀 System:**`,Markdown 粗體格式

#### Scenario: 移除 HTML 顏色標記
- **GIVEN** 任何對話標題
- **WHEN** 顯示標題
- **THEN** 不使用 HTML `<span>` 標籤設定顏色,依賴 QMarkdownView 預設樣式

### Requirement: Conversation History Management
應用 SHALL 累積對話歷史為 Markdown 字串,使用 setValue() 重新渲染。

#### Scenario: 累積對話歷史
- **GIVEN** 已有 3 輪對話
- **WHEN** 新增第 4 輪對話
- **THEN** `self.conversation_history` 包含全部 4 輪對話的 Markdown 文字

#### Scenario: 完整重渲染
- **GIVEN** 接收到新訊息
- **WHEN** 呼叫 `display_message()`
- **THEN** 呼叫 `self.resultText.setValue(self.conversation_history)` 重新渲染全部歷史

#### Scenario: 串流回應即時顯示
- **GIVEN** Claude 串流回應中
- **WHEN** 接收到新的 TextBlock
- **THEN** 累加到 `self.conversation_history` 並 setValue() 更新顯示

### Requirement: Paragraph Spacing
應用 SHALL 使用標準 Markdown 段落間距,避免過大間距。

#### Scenario: 段落間距正常
- **GIVEN** 對話包含多個段落
- **WHEN** 渲染顯示
- **THEN** 段落間距符合標準 Markdown 渲染 (約 1em),不應過大

#### Scenario: 移除 HTML `<p>` 標籤
- **GIVEN** 任何對話內容
- **WHEN** 渲染顯示
- **THEN** 不使用 HTML `<p>` 標籤包裹內容,直接使用 Markdown 換行

## REMOVED Requirements

### ~~Requirement: XSS Protection~~
**移除原因:** QMarkdownView 基於 `python-markdown`,自動處理 HTML 跳脫與安全性,無需自訂 XSS 防護。

### ~~Requirement: Code Block Styling~~
**移除原因:** QMarkdownView 透過 `codehilite` 擴展自動處理程式碼區塊樣式與語法高亮,無需自訂樣式。

### ~~Requirement: Performance Optimization (append)~~
**移除原因:** QMarkdownView 不支援 `append()` 方法,改用 `setValue()` 完整重渲染。短期對話 (50 輪內) 效能影響可忽略。
