"""
main.py
Attendance Management System - Main Entry Point
Run this file to start the application. It opens the Login window;
after a successful login, the Dashboard opens automatically.

Usage:
    py -3.11 main.py
"""

import sys
from PyQt5.QtWidgets import QApplication

from ui.login_windows import LoginWindow

from theme import apply_saved_theme


def main():
    app = QApplication(sys.argv)
    apply_saved_theme()
    window = LoginWindow()
    window.show()
    sys.exit(app.exec_())




if __name__ == "__main__":
    main()