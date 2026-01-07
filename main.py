import sys
import logging
import asyncio
from PySide6.QtWidgets import QApplication
from qasync import QEventLoop
from src.main_window import MainWindow

# 設定 logging
logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(message)s",
    level=logging.INFO,
    filename=None,
    encoding="utf-8",
)

def main():
    app = QApplication(sys.argv)

    # 設定 qasync 事件循環以支援 asyncio
    loop = QEventLoop(app)
    asyncio.set_event_loop(loop)

    main_window = MainWindow()
    main_window.show()
    logging.info("顯示主視窗。")

    with loop:
        loop.run_forever()

if __name__ == "__main__":
    main()
