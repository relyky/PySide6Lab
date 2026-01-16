# Change: 改用 QMarkdownView 實作完整 Markdown 渲染

## Why
Claude AI 回應的文字格式為 Markdown。目前實作存在以下問題:
1. **段落間距過大** - 自訂 HTML 轉換導致 `<p>` 標籤間距不自然
2. **表格無法渲染** - 自訂正則表達式未實作表格支援
3. **連結無法點擊** - QTextBrowser 禁用外部連結
4. **Markdown 支援不完整** - 僅支援基本語法,缺少引用、任務列表、語法高亮等

改用 QMarkdownView 可提供完整 Markdown 規範支援與專業渲染效果。

## What Changes
- 將 resultText 元件從 QTextBrowser 改為 QMarkdownView (基於 QWebEngineView)
- 在 `__init__()` 中動態替換元件 (QWebEngineView 無法在 Qt Designer 設計)
- 簡化 `display_message()` 方法,移除自訂 HTML 轉換邏輯
- 累積對話歷史為 Markdown 字串,使用 `setValue()` 重新渲染
- 支援完整 Markdown 規範:表格、代碼高亮、連結點擊、引用等
- 保留現有對話記錄結構([Turn X] emoji Owner:)

## Impact
- 影響的規格: `specs/ui-display/spec.md` (修改)
- 影響的程式碼:
  - `src/main_window.py` - 替換元件、重構 `display_message()`、移除 `_markdown_to_html()`
  - `ui/main_window.ui` - 保持 QTextBrowser 作為佔位符 (無需修改)
- 新增依賴: `qmarkdownview>=0.2` (已安裝)
