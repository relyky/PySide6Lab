import logging
import asyncio
from PySide6.QtWidgets import QMainWindow
from claude_agent_sdk import ClaudeSDKClient, AssistantMessage, TextBlock, ClaudeAgentOptions
from main_window_ui import Ui_MainWindow

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        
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
  
        # 處理訊息並顯示結果
        await self.process_message(cleaned_input)

        # 清空輸入框
        self.inputText.clear()

    async def _ensure_client_connected(self):
        """確保 client 已連接"""
        if not self.client_connected:
            await self.client.connect()
            self.client_connected = True

    async def process_message(self, prompt: str):
        # Activate loading indicator
        self.progressBar.setRange(0, 0)  # loading
        
        logging.debug(f"收到訊息: {prompt}")

        # 確保 client 已連接
        await self._ensure_client_connected()

        # 發送查詢（在同一個會話中）
        await self.client.query(prompt)

        # Process response
        async for message in self.client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
						# 顯示到結果區域
                        self.resultText.appendPlainText(block.text)
                        logging.info(f"回應訊息 [TextBlock]: {block.text}")
                        
        # Deactivate loading indicator
        self.progressBar.setRange(0, 100)

    def closeEvent(self, event):
        """視窗關閉時清理資源"""
        if self.client_connected:
            # 創建異步任務來斷開連接
            asyncio.create_task(self.cleanup())
        event.accept()

    async def cleanup(self):
        """清理資源"""
        if self.client_connected:
            await self.client.disconnect()
            self.client_connected = False
