#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""將 .ui 檔案轉換為 Python 程式碼"""

import sys
import os
import subprocess

def convert_ui_to_py(ui_file, py_file):
    """使用 pyside6-uic 轉換 UI 檔案"""

    # 取得虛擬環境中的 pyside6-uic 路徑
    venv_path = os.path.join(os.path.dirname(__file__), '.venv', 'Scripts', 'pyside6-uic.exe')

    if not os.path.exists(venv_path):
        print(f"找不到 pyside6-uic: {venv_path}")
        return False

    # 執行轉換
    cmd = [venv_path, ui_file, '-o', py_file]
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode == 0:
        print(f"成功轉換: {ui_file} -> {py_file}")
        return True
    else:
        print(f"轉換失敗: {result.stderr}")
        return False

if __name__ == '__main__':
    convert_ui_to_py('ui\main_window.ui', 'src\main_window_ui.py')
