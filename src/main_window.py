import logging
import asyncio
import sys
import os
from typing import Literal
from PySide6.QtWidgets import QMainWindow, QFileDialog
from claude_agent_sdk import ClaudeSDKClient, AssistantMessage, TextBlock, ClaudeAgentOptions
from .main_window_ui import Ui_MainWindow

# 定義類型 MsgOwner
OwnerType = Literal['You', 'Claude', 'System']

# 檔案大小限制: 1 MB
MAX_FILE_SIZE = 1 * 1024 * 1024

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        # 替換 resultText 為 QMarkdownView
        from QMarkdownView import MarkdownView, LinkMiddlewarePolicy

        markdown_view = MarkdownView(self.centralwidget)
        markdown_view.setObjectName("resultText")

        # 設定 Markdown 擴展
        markdown_view.setExtensions([
            "markdown.extensions.tables",          # 表格支援
            "markdown.extensions.extra",           # 額外功能
            "markdown.extensions.fenced_code",     # 程式碼區塊
            "markdown.extensions.codehilite",      # 代碼高亮
        ])

        # 設定連結行為 (在新分頁開啟)
        markdown_view.setLinkMiddlewarePolicy(LinkMiddlewarePolicy.OpenNewTab)

        # 替換佈局中的元件
        self.verticalLayout.replaceWidget(self.resultText, markdown_view)
        self.resultText.deleteLater()
        self.resultText = markdown_view

        # 用於 display_message 函式
        self.conversation_history = ""  # 累積對話歷史
        self.display_latest_owner = None
        self.display_latest_turn_num = None
        
        system_prompt = """
You are a professional assistant whose native language is Taiwanese Traditional Chinese (zh-TW).

**Response Principles**:

- Demonstrate your work process.
- Omit greetings and small talk.
"""
        options = ClaudeAgentOptions(system_prompt=system_prompt)

        # 初始化持久的 ClaudeSDKClient
        self.client = ClaudeSDKClient(options)
        self.client_connected = False
        self.turn_count = 0 # 對話次數

        # 連接按鈕點擊事件
        self.btnSend.clicked.connect(self.on_send_clicked)
        self.btnUpload.clicked.connect(self.on_upload_clicked)

    def on_send_clicked(self):
        # 使用 asyncio 執行異步任務
        asyncio.create_task(self._process_and_display())

    async def _process_and_display(self):
        # 取得輸入文字
        cleaned_input = self.inputText.toPlainText().strip()
                
		# 若輸入空字串則不處理
        if not cleaned_input:
            return
  
        # 送出 prmopt
        self.turn_count += 1
        await self.process_query(cleaned_input, self.turn_count)

        # 清空輸入框
        self.inputText.clear()
        
        # 等待結果
        await self.process_response(self.turn_count)

    async def _ensure_client_connected(self):
        """確保 client 已連接"""
        if not self.client_connected:
            await self.client.connect()
            self.client_connected = True

    async def process_query(self, prompt: str, turn_num: int):
        """送出 prompt 給 Claude 進行處理"""        
        try:
            logging.info(f"收到訊息: {prompt}")
        
            # UX 防呆
            self.btnSend.setEnabled(False)

            # 確保 client 已連接
            await self._ensure_client_connected()

		    # 顯示輸入收到訊息: [Turn {trun_num}] 😀 You:
            self.display_message('You', turn_num, prompt)

            # 發送查詢（在同一個會話中）
            await self.client.query(prompt)
        except Exception as e:
            logging.exception('process_query 出現例外! ' + str(e))
            self.display_message('System', turn_num, f"process_query 出現例外! {e}")
            raise e
        finally:
            # UX 防呆
            self.btnSend.setEnabled(True)        
                        
    async def process_response(self, turn_num: int):
        """處理 Claude 的回應並顯示即時進度"""
        try:
            # Activate loading indicator
            self.progressBar.setRange(0, 0)  # loading
                            
            # [Turn {turn_num}] 💭 Claude:
            async for message in self.client.receive_response():
                if isinstance(message, AssistantMessage):
                    for block in message.content:
                        if isinstance(block, TextBlock):
						    # 顯示到結果區域: [Turn {turn_num}] 💭 Claude:
                            logging.info(f"回應訊息 [TextBlock]: {block.text}")
                            self.display_message('Claude', turn_num, block.text)
                                        
            logging.info(f"[After Response] 回應訊息結束")

        except Exception as e:
            logging.exception('process_response 出現例外! ' + str(e))
            self.display_message('System', turn_num, f"process_response 出現例外! {e}")
            raise e
        finally:
            # Deactivate loading indicator
            self.progressBar.setRange(0, 100)                    
                
    def closeEvent(self, event):
        """視窗關閉時直接退出程式"""
        event.ignore() # 暫緩退出讓資源可以非同步清理
        asyncio.create_task(self._cleanup_and_exit())
        
    async def _cleanup_and_exit(self):
        """清理資源並直接退出應用程式"""
        if(self.client_connected):
            try:
                await self.client.disconnect()
            except RuntimeError as e:
                # 忽略 anyio cancel scope 錯誤
                # 應用程式退出時，作業系統會自動清理資源
                logging.warning(f"清理時發生錯誤（已忽略）: {e}")
            finally:
                self.client_connected = False
        
        # 清理完成，直接終止程式
        logging.info("退出應用。")
        sys.exit(0)

    def display_message(self, owner: OwnerType, turn_num: int, text_message: str):
        """用於統一顯示結果訊息 (Markdown 格式)"""
        title_changed = False
        if self.display_latest_owner is None or self.display_latest_owner != owner or self.display_latest_turn_num != turn_num:
            self.display_latest_owner = owner
            self.display_latest_turn_num = turn_num
            title_changed = True

        # 定義 emoji
        emojis = {
            'You': '😀',
            'Claude': '💭',
            'System': '💀'
        }

        # 累加標題 (Markdown 格式)
        if title_changed:
            emoji = emojis.get(owner, '')
            # 使用 Markdown 粗體語法 (**text**)
            self.conversation_history += f"\n\n**[Turn {turn_num}] {emoji} {owner}:**\n\n"

        # 累加訊息內容 (已是 Markdown 格式,直接附加)
        self.conversation_history += text_message + "\n"

        # 重新渲染整個對話歷史
        self.resultText.setValue(self.conversation_history)

    def on_upload_clicked(self):
        """處理檔案上傳按鈕點擊事件"""
        # 開啟檔案選擇對話框
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "選擇檔案",
            "",
            "Text Files (*.csv *.json *.md)"
        )

        # 如果使用者取消選擇
        if not file_path:
            return

        # 建立異步任務處理檔案
        asyncio.create_task(self._process_uploaded_file(file_path))

    def _validate_file(self, file_path: str) -> tuple[bool, str]:
        """
        驗證檔案大小與格式
        Returns: (is_valid, error_message)
        """
        # 檢查檔案是否存在
        if not os.path.exists(file_path):
            return False, "檔案不存在"

        # 檢查檔案大小
        try:
            file_size = os.path.getsize(file_path)
            if file_size > MAX_FILE_SIZE:
                size_mb = file_size / (1024 * 1024)
                return False, f"檔案大小 ({size_mb:.2f} MB) 超過 1 MB 限制"
        except OSError as e:
            return False, f"無法讀取檔案大小: {e}"

        # 檢查副檔名
        _, ext = os.path.splitext(file_path)
        ext = ext.lower()
        if ext not in ['.csv', '.json', '.md']:
            return False, f"不支援的檔案格式 {ext},僅支援 .csv, .json, .md"

        return True, ""

    def _read_file_content(self, file_path: str) -> str:
        """
        讀取檔案內容 (UTF-8 編碼)
        Raises: ValueError 如果讀取失敗
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except UnicodeDecodeError:
            raise ValueError("檔案編碼錯誤,請確保檔案為 UTF-8 編碼")
        except PermissionError:
            raise ValueError("無法讀取檔案,請檢查檔案權限")
        except Exception as e:
            raise ValueError(f"讀取檔案時發生錯誤: {e}")

    def _format_file_message(self, file_path: str, content: str) -> str:
        """
        格式化檔案訊息,加入檔案資訊標註
        """
        # 取得檔案資訊
        file_name = os.path.basename(file_path)
        file_size = os.path.getsize(file_path)
        _, ext = os.path.splitext(file_path)

        # 格式化檔案大小
        if file_size < 1024:
            size_str = f"{file_size} B"
        elif file_size < 1024 * 1024:
            size_str = f"{file_size / 1024:.1f} KB"
        else:
            size_str = f"{file_size / (1024 * 1024):.2f} MB"

        # 判斷檔案類型
        file_type = {
            '.csv': 'CSV',
            '.json': 'JSON',
            '.md': 'Markdown'
        }.get(ext.lower(), ext.upper())

        # 組合訊息
        message = f"""📎 檔案上傳
- 檔名: {file_name}
- 類型: {file_type}
- 大小: {size_str}

---
{content}"""

        return message

    async def _process_uploaded_file(self, file_path: str):
        """異步處理上傳的檔案"""
        try:
            # 禁用按鈕
            self.btnUpload.setEnabled(False)
            self.btnSend.setEnabled(False)

            # 驗證檔案
            is_valid, error_msg = self._validate_file(file_path)
            if not is_valid:
                self.display_message('System', 0, f"檔案驗證失敗: {error_msg}")
                return

            # 讀取檔案內容
            try:
                content = self._read_file_content(file_path)
            except ValueError as e:
                self.display_message('System', 0, str(e))
                return

            # 格式化訊息
            formatted_message = self._format_file_message(file_path, content)

            # 送給 Claude 分析
            self.turn_count += 1
            await self.process_query(formatted_message, self.turn_count)
            await self.process_response(self.turn_count)

        except Exception as e:
            logging.exception('_process_uploaded_file 出現例外! ' + str(e))
            self.display_message('System', 0, f"處理檔案時發生錯誤: {e}")
        finally:
            # 恢復按鈕狀態
            self.btnUpload.setEnabled(True)
            self.btnSend.setEnabled(True)
        