import sys
import logging
import asyncio
from PySide6.QtWidgets import QApplication, QMainWindow
from qasync import QEventLoop
from claude_agent_sdk import query, AssistantMessage, TextBlock
from main_window_ui import MainWindow_Ui

class MainWindow(QMainWindow, MainWindow_Ui):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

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
    
    async def process_message(self, prompt: str) -> str:
        # Process response
        logging.debug(f"收到訊息: {prompt}")
        full_response = ""
        async for message in query(prompt=prompt):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        full_response += block.text
                        logging.info(f"Claude: {block.text}")

        logging.debug(f"回應訊息: {full_response}")
        return full_response

def main():
    app = QApplication(sys.argv)

    # 設定 qasync 事件循環以支援 asyncio
    loop = QEventLoop(app)
    asyncio.set_event_loop(loop)

    main_window = MainWindow()
    main_window.show()

    with loop:
        loop.run_forever()

if __name__ == "__main__":
    main()
