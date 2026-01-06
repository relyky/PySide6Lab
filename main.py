import sys
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QApplication

def main():
    app = QApplication(sys.argv)    
    loader = QUiLoader()
    
    main_window = loader.load("main_window.ui")
    main_window.show()
    
    app.exec()

if __name__ == "__main__":
    main()
