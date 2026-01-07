import logging
import asyncio
from PySide6.QtWidgets import QMainWindow
from claude_agent_sdk import ClaudeSDKClient, AssistantMessage, TextBlock
from main_window_ui import Ui_MainWindow

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        # 初始化持久的 ClaudeSDKClient
        self.client = ClaudeSDKClient()
        self.client_connected = False

        # 連接按鈕點擊事件
        self.btnSend.clicked.connect(self.on_send_clicked)

    def on_send_clicked(self):
        # 取得輸入文字
        input_text = self.inputText.toPlainText()

        # 使用 asyncio 執行異步任務
        asyncio.create_task(self._process_and_display(input_text))

    async def _process_and_display(self, input_text: str):
        # 處理訊息並顯示結果
        full_response = await self.process_message(input_text)

        # 顯示到結果區域
        self.resultText.appendPlainText(full_response)

        # 清空輸入框
        self.inputText.clear()

    async def ensure_client_connected(self):
        """確保 client 已連接"""
        if not self.client_connected:
            await self.client.connect()
            self.client_connected = True

    async def process_message(self, prompt: str) -> str:
        # Process response
        self.progressBar.setRange(0, 0)  # loading
        logging.debug(f"收到訊息: {prompt}")
        full_response = ""

        # 確保 client 已連接
        await self.ensure_client_connected()

        # 發送查詢（在同一個會話中）
        await self.client.query(prompt)

        # 接收回應
        async for message in self.client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        full_response += block.text
                        logging.info(f"Claude: {block.text}")

        logging.debug(f"回應訊息: {full_response}")
        self.progressBar.setRange(0, 100)
        return full_response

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
