# -*- coding: utf-8 -*-
"""Trình khởi chạy dùng khi đóng gói .exe bằng PyInstaller (app.py, config.json đặt cạnh file .exe)."""
import os
import sys
import threading
import webbrowser

from streamlit.web import cli as stcli

if __name__ == "__main__":
    base = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
    lan = "--lan" in sys.argv
    sys.argv = ["streamlit", "run", os.path.join(base, "app.py"),
                "--global.developmentMode=false",
                "--server.headless=true",   # tránh hỏi email lần đầu; tự mở trình duyệt bên dưới
                "--browser.gatherUsageStats=false",
                "--server.port=8501",
                f"--server.address={'0.0.0.0' if lan else 'localhost'}"]
    threading.Timer(4, lambda: webbrowser.open("http://localhost:8501")).start()
    sys.exit(stcli.main())
