# Implementation Tasks

## 1. QMarkdownView 元件整合
- [ ] 1.1 在 `MainWindow.__init__()` 中匯入 QMarkdownView
- [ ] 1.2 建立 MarkdownView 實例並設定 objectName 為 "resultText"
- [ ] 1.3 設定 Markdown 擴展 (tables, extra, fenced_code, codehilite)
- [ ] 1.4 設定連結點擊策略為 OpenNewTab
- [ ] 1.5 使用 `verticalLayout.replaceWidget()` 替換原有 resultText
- [ ] 1.6 初始化對話歷史變數 `self.conversation_history = ""`

## 2. display_message() 方法重構
- [ ] 2.1 移除 HTML 顏色配置字典
- [ ] 2.2 改用 Markdown 粗體語法標註對話標題
- [ ] 2.3 累加訊息到 `self.conversation_history` 字串
- [ ] 2.4 使用 `self.resultText.setValue()` 重新渲染全部歷史

## 3. 移除不需要的程式碼
- [ ] 3.1 刪除 `_markdown_to_html()` 方法 (第 142-194 行)
- [ ] 3.2 移除 HTML 特殊字元跳脫邏輯
- [ ] 3.3 移除 HTML 樣式相關程式碼

## 4. 測試與驗證
- [ ] 4.1 測試純文字訊息顯示
- [ ] 4.2 測試包含粗體/斜體的訊息
- [ ] 4.3 測試包含程式碼區塊的訊息 (驗證語法高亮)
- [ ] 4.4 測試包含列表的訊息
- [ ] 4.5 測試包含標題的訊息
- [ ] 4.6 測試表格渲染
- [ ] 4.7 測試連結點擊開啟
- [ ] 4.8 測試段落間距正常
- [ ] 4.9 測試檔案上傳後的 Markdown 顯示
