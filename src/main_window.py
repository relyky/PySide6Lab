import logging
import asyncio
import sys
from typing import Literal
from PySide6.QtWidgets import QMainWindow
from claude_agent_sdk import ClaudeSDKClient, AssistantMessage, TextBlock, ClaudeAgentOptions
from .main_window_ui import Ui_MainWindow

# 定義類型 MsgOwner
OwnerType = Literal['You', 'Claude', 'System']

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        
        # 用於 display_message 函式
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
        """用於統一顯示結果訊息"""
        title_changed = False
        if self.display_latest_owner is None or self.display_latest_owner != owner or self.display_latest_turn_num != turn_num:
            self.display_latest_owner = owner
            self.display_latest_turn_num = turn_num
            title_changed = True
        
        # Determine the owner: 💭 Claude, 😀 You, 💀 System.    
        if title_changed:
            self.resultText.appendPlainText(f"[Turn {turn_num}] {"😀 You: " if owner == "You" else "💭 Claude: " if owner == "Claude" else "💀 System: "}")
        
        # Display message    
        self.resultText.appendPlainText(text_message)
        