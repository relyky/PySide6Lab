# Design: 改用 QMarkdownView 實作 Markdown 渲染

## Context
目前應用使用 QTextBrowser + 自訂 HTML 轉換方式顯示 Claude AI 的 Markdown 回應。經測試發現此方案存在嚴重問題:

**實測問題:**
1. **段落間距過大** - HTML `<p>` 標籤預設 margin 導致視覺效果不佳
2. **表格無法渲染** - 自訂正則表達式未實作表格支援
3. **連結無法點擊** - QTextBrowser 禁用了 openExternalLinks
4. **Markdown 支援不完整** - 僅支援基本語法,缺少引用、任務列表、語法高亮等

**技術限制:**
- 自訂正則轉換難以處理複雜 Markdown 語法（巢狀列表、表格、引用）
- QTextBrowser HTML 子集支援有限,無法實現完整 Markdown 體驗
- 維護自訂轉換器成本高,容易產生 bug

**解決方案:**
改用 QMarkdownView 套件,提供專業的 Markdown 渲染能力。

**利害關係人:**
- 使用者:需要正確渲染表格、連結、程式碼高亮等完整 Markdown 功能
- 開發者:需穩定可靠的渲染方案,避免重新發明輪子

## Goals / Non-Goals

**Goals:**
- 完整支援 Markdown 規範 (表格、引用、任務列表、程式碼高亮)
- 連結可點擊開啟於新分頁
- 段落間距符合標準 Markdown 渲染效果
- 使用成熟套件而非自訂轉換,提高可靠性
- 保持對話記錄結構 ([Turn X] emoji Owner:)

**Non-Goals:**
- 不實作 Markdown 編輯器功能 (僅需顯示)
- 不支援 PDF 匯出 (QMarkdownView 有此功能但不使用)
- 不客製化 Markdown 渲染樣式 (使用預設樣式)

## Decisions

### 1. 元件選擇: QMarkdownView vs QTextBrowser
**決策:** 使用 QMarkdownView (基於 QWebEngineView)

**理由:**
- **完整 Markdown 支援:** 基於 `python-markdown`,支援標準 Markdown 規範
- **專業渲染:** 使用 Web 引擎渲染,與 GitHub/VSCode 等平台一致的視覺效果
- **內建表格支援:** 透過 `markdown.extensions.tables` 擴展
- **連結可點擊:** 支援 3 種連結策略 (OpenNewTab, OpenSidePanel, Ignore)
- **語法高亮:** 透過 `codehilite` 擴展支援程式碼高亮
- **穩定可靠:** 專為 PySide6 設計,無需自行處理相容性

**QTextBrowser 方案的缺陷:**
- HTML 子集支援有限,無法渲染表格
- 需自訂正則轉換,維護成本高
- 無法實現專業的 Markdown 渲染效果

**技術細節:**
```python
from QMarkdownView import MarkdownView, LinkMiddlewarePolicy

markdown_view = MarkdownView(parent)
markdown_view.setExtensions([
    "markdown.extensions.tables",      # 表格支援
    "markdown.extensions.extra",       # 額外功能 (縮寫、定義列表等)
    "markdown.extensions.fenced_code", # 圍欄程式碼區塊
    "markdown.extensions.codehilite",  # 程式碼語法高亮
])
markdown_view.setLinkMiddlewarePolicy(LinkMiddlewarePolicy.OpenNewTab)
```

### 2. UI 元件整合策略
**決策:** 程式碼方式動態建立 QMarkdownView,替換 UI 檔案中的 QTextBrowser

**理由:**
- **QWebEngineView 限制:** Qt Designer 不支援直接設計 QWebEngineView 及其子類別
- **保持 UI 設計流程:** 保留 `.ui` 檔案中的 QTextBrowser 作為佔位符
- **動態替換:** 在 `MainWindow.__init__()` 使用 `QLayout.replaceWidget()` 替換元件

**實作位置:** `src/main_window.py:17-42` (MainWindow.__init__)

**程式碼結構:**
```python
def __init__(self):
    super().__init__()
    self.setupUi(self)  # 載入 UI (包含 QTextBrowser 佔位符)

    # 建立 QMarkdownView
    from QMarkdownView import MarkdownView, LinkMiddlewarePolicy
    markdown_view = MarkdownView(self.centralwidget)
    markdown_view.setObjectName("resultText")

    # 設定擴展與連結策略
    markdown_view.setExtensions([...])
    markdown_view.setLinkMiddlewarePolicy(LinkMiddlewarePolicy.OpenNewTab)

    # 替換佈局中的元件
    self.verticalLayout.replaceWidget(self.resultText, markdown_view)
    self.resultText.deleteLater()  # 刪除舊元件
    self.resultText = markdown_view  # 更新參考
```

**優點:**
- 保持 Qt Designer 設計流程
- 支援 QWebEngineView 整合
- 程式碼清晰易懂

### 3. 對話歷史管理策略
**決策:** 累積 Markdown 字串,使用 `setValue()` 重新渲染全部歷史

**理由:**
- **QMarkdownView API 限制:** 不支援 `append()` 方法,僅支援 `setValue()`
- **完整重渲染:** 每次新訊息時重設全部內容,確保渲染一致性
- **簡化邏輯:** 無需維護複雜的增量渲染邏輯

**實作細節:**
```python
class MainWindow(QMainWindow):
    def __init__(self):
        # ... 其他初始化
        self.conversation_history = ""  # 累積對話歷史

    def display_message(self, owner, turn_num, text):
        # 判斷是否需要新增標題
        if title_changed:
            self.conversation_history += f"\n\n**[Turn {turn_num}] {emoji} {owner}:**\n\n"

        # 累加訊息內容 (已是 Markdown 格式)
        self.conversation_history += text + "\n"

        # 重新渲染整個對話歷史
        self.resultText.setValue(self.conversation_history)
```

**效能考量:**
- **短期:** 對話在 20 輪內,重渲染效能影響可忽略
- **長期:** 對話超過 50 輪時,可考慮限制歷史長度或分頁
- **Web 引擎優勢:** QWebEngineView 渲染效能優於 QTextBrowser

### 4. Markdown 格式化策略
**決策:** 直接使用 Markdown 格式,移除所有 HTML 轉換邏輯

**理由:**
- Claude AI 回應本身就是 Markdown 格式,無需轉換
- 對話標題使用 Markdown 粗體語法 (`**text**`) 而非 HTML
- 簡化程式碼,移除 `_markdown_to_html()` 方法

**對話格式範例:**
```markdown
**[Turn 1] 😀 You:**

這是用戶的訊息內容

**[Turn 1] 💭 Claude:**

這是 Claude 的回應,支援 **粗體**、*斜體*、`程式碼` 等格式。

| 標題 | 內容 |
|------|------|
| A    | 資料 |
```

**樣式改進:**
- 移除 HTML 顏色標記 (QMarkdownView 預設樣式已足夠清晰)
- 依賴 Markdown 換行與段落語法
- 標題使用粗體而非 HTML `<span>` 標籤

### 5. 連結處理策略
**決策:** 使用 `LinkMiddlewarePolicy.OpenNewTab` 開啟外部連結

**理由:**
- **用戶體驗:** 避免覆蓋當前應用視窗
- **安全性:** 使用系統預設瀏覽器開啟,避免在應用內渲染不信任內容
- **QMarkdownView 內建:** 無需自訂連結處理邏輯

**其他選項 (不採用):**
- `OpenSidePanel`: 在側邊面板開啟 (應用無側邊面板設計)
- `Ignore`: 忽略連結 (降低用戶體驗)

## Risks / Trade-offs

### 風險 1: QWebEngineView 記憶體使用較高
**影響:** 相比 QTextBrowser,Web 引擎消耗更多記憶體 (約 50-100 MB)

**緩解:**
- 監控記憶體使用,必要時優化
- 對話歷史限制在合理範圍 (如最近 100 輪)
- 現代電腦記憶體充足,此影響可接受

### 風險 2: 首次渲染延遲
**影響:** QWebEngineView 初始化需要時間 (約 100-200ms)

**緩解:**
- 在 `__init__()` 預先建立元件,分攤初始化成本
- 首次渲染延遲對用戶體驗影響不大

### 風險 3: 大量對話歷史重渲染效能
**影響:** 每次新訊息都 `setValue()` 全部歷史,對話很長時可能慢

**緩解:**
- 短期:對話在 50 輪內,效能影響可忽略
- 長期:限制歷史長度或實作分頁
- Web 引擎渲染效率高,實測效能通常良好

### 風險 4: 新增外部依賴
**影響:** 專案新增 `qmarkdownview` 依賴

**緩解:**
- 套件已安裝 (`qmarkdownview>=0.2`)
- 套件穩定且專為 PySide6 設計
- 避免重新發明輪子,符合工程最佳實踐

### 取捨: 簡潔性 vs 功能性
- **選擇:** 優先功能性,使用成熟套件提供完整 Markdown 支援
- **原因:**
  - 自訂 HTML 轉換方案已證實不可行（段落間距、表格、連結問題）
  - 使用專業套件提高可靠性,降低維護成本
  - 完整 Markdown 支援顯著提升用戶體驗
- **符合 MVP 原則:** 避免重新發明輪子,使用成熟解決方案

## Migration Plan

### 破壞性變更
- UI 元件從 QTextBrowser 改為 QMarkdownView (QWebEngineView 子類別)
- `display_message()` 內部實作改為累積 Markdown 字串
- 移除 `_markdown_to_html()` 方法

### 向後相容性
- `display_message()` 方法簽名不變
- 對話記錄格式維持一致 ([Turn X] emoji Owner:)
- 檔案上傳功能不受影響

### 部署步驟
1. 修改 `src/main_window.py`:
   - 在 `__init__()` 中建立 QMarkdownView 並替換 resultText
   - 重構 `display_message()` 為累積 Markdown 字串
   - 移除 `_markdown_to_html()` 方法與相關 HTML 邏輯
2. 測試所有 Markdown 格式:
   - 粗體、斜體、程式碼區塊
   - 表格渲染
   - 連結點擊
   - 列表、標題
3. 驗證異步處理不受影響
4. 提交變更

### 回滾計畫
- 若發現嚴重問題,可回退到 QTextBrowser 方案
- Git 可快速恢復到上一版本
- `.ui` 檔案已保留 QTextBrowser 佔位符,方便回滾

## Open Questions

### 1. 是否需要客製化 Markdown 樣式?
**目前決策:** 使用 QMarkdownView 預設樣式

**未來考量:** 若需調整字體大小、顏色等,可透過 CSS 客製化

### 2. 是否需要限制對話歷史長度?
**目前決策:** 不限制,全部保留

**未來考量:** 若對話超過 100 輪,考慮限制為最近 N 輪或實作分頁

### 3. 是否需要支援 Markdown 匯出?
**目前決策:** 不支援

**未來考量:** QMarkdownView 支援 PDF 匯出,可根據需求啟用
