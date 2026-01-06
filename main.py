import sys
from PySide6.QtWidgets import QApplication, QMainWindow
from main_window import Ui_MainWindow

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        # 連接按鈕點擊事件
        self.btnSend.clicked.connect(self.on_send_clicked)

    def on_send_clicked(self):
        # 取得輸入文字
        input_text = self.inputText.toPlainText()

        # 顯示到結果區域
        self.resultText.appendPlainText(input_text)

        # 清空輸入框
        self.inputText.clear()

def main():
    app = QApplication(sys.argv)

    main_window = MainWindow()
    main_window.show()

    app.exec()

if __name__ == "__main__":
    main()
