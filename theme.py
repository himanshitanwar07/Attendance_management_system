"""
theme.py
Attendance Management System - App-wide theme helper
Provides light/dark QSS stylesheets and a function to apply them to the
whole running application. The preference is remembered via QSettings so
it persists across restarts.
"""

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QSettings

LIGHT_QSS = """
    QWidget {
        background-color: #eef2f7;
        color: #1a2b3c;
    }
    QLineEdit, QComboBox, QListWidget, QTableWidget, QCalendarWidget {
        background-color: white;
        color: #1a2b3c;
    }
    QPushButton {
        color: #1a2b3c;
    }
"""

DARK_QSS = """
    QWidget {
        background-color: #1c1f26;
        color: #e6e8eb;
    }
    QLineEdit, QComboBox, QListWidget, QTableWidget, QCalendarWidget {
        background-color: #2a2e37;
        color: #e6e8eb;
        border: 1px solid #3a3f4b;
    }
    QPushButton {
        color: #e6e8eb;
    }
    QLabel {
        color: #e6e8eb;
    }
    QHeaderView::section {
        background-color: #2a2e37;
        color: #e6e8eb;
    }
    QMenu, QMessageBox {
        background-color: #2a2e37;
        color: #e6e8eb;
    }
"""


def get_settings():
    return QSettings("AttendanceManagementSystem", "Preferences")


def is_dark_mode():
    return get_settings().value("dark_mode", False, type=bool)


def apply_theme(dark: bool):
    """Applies the chosen theme app-wide and saves the preference."""
    app = QApplication.instance()
    if app is not None:
        app.setStyleSheet(DARK_QSS if dark else LIGHT_QSS)
    get_settings().setValue("dark_mode", dark)


def apply_saved_theme():
    """Call this once at app startup (e.g. in the login window) to restore
    whichever theme the user had selected last time."""
    apply_theme(is_dark_mode())