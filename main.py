import sys
import os
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QTabWidget, QSystemTrayIcon, QMenu, QMessageBox
)
from PySide6.QtGui import QIcon, QAction
from PySide6.QtCore import QTimer, QTime

from database import Database
from calendar_tab import CalendarTab
from budget_tab import BudgetTab
from loans_tab import LoansTab


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("BublikTime")
        self.setFixedSize(1200, 650)

        base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        icon_path = os.path.join(base_dir, "icon.ico")
        app_icon = QIcon(icon_path) if os.path.exists(icon_path) else QIcon()
        self.setWindowIcon(app_icon)

        self.db = Database("app.db")

        self.tab_widget = QTabWidget()
        self.setCentralWidget(self.tab_widget)

        self.calendar_tab = CalendarTab(self.db)
        self.budget_tab = BudgetTab(self.db)
        self.loans_tab = LoansTab(self.db)

        self.tab_widget.addTab(self.calendar_tab, "Календарь и задачи")
        self.tab_widget.addTab(self.budget_tab, "Бухгалтерия")
        self.tab_widget.addTab(self.loans_tab, "Кредиты, рассрочки, ипотека")

        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(app_icon)
        self.tray_icon.setToolTip("BublikTime — планировщик задач и финансов")

        tray_menu = QMenu()

        show_action = QAction("Открыть окно", self)
        show_action.triggered.connect(self.show_from_tray)
        tray_menu.addAction(show_action)

        tray_menu.addSeparator()

        quit_action = QAction("Выход", self)
        quit_action.triggered.connect(self.quit_from_tray)
        tray_menu.addAction(quit_action)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()

        self._really_quit = False

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.check_reminders)
        self.timer.start(60000)

    def show_from_tray(self):
        self.show()
        self.raise_()
        self.activateWindow()

    def quit_from_tray(self):
        self._really_quit = True
        self.tray_icon.hide()
        self.close()

    def check_reminders(self):
        tasks = self.db.get_tasks_for_today()
        current_time = QTime.currentTime().toString("HH:mm")
        for task in tasks:
            if task["done"]:
                continue
            if task["time"] == current_time:
                title = task["title"] or "Задача"
                self.tray_icon.showMessage(
                    "Напоминание",
                    f"Время задачи: {title}",
                    QSystemTrayIcon.Information,
                    10000
                )

    def closeEvent(self, event):
        if self._really_quit:
            event.accept()
            return

        event.ignore()
        self.hide()
        if self.tray_icon.isVisible():
            self.tray_icon.showMessage(
                "BublikTime",
                "Приложение свернуто в трей.\n"
                "Чтобы выйти, используйте пункт «Выход» в меню трея.",
                QSystemTrayIcon.Information,
                4000
            )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    app.setStyle("Fusion")
    app.setStyleSheet("""
        QWidget { background-color: #131416; color: #EDEDED; font-size: 13px; }
        QTabWidget::pane { border: 1px solid #2A2B2E; border-radius: 10px; }
        QTabBar::tab { background: #1B1C1F; padding: 8px 14px; margin-right: 2px;
                       border: 1px solid #2A2B2E; border-bottom: none;
                       border-top-left-radius: 10px; border-top-right-radius: 10px; }
        QTabBar::tab:selected { background: #24262A; }
        QTabBar::tab:hover { background: #202226; }
        QPushButton { background: #1F2226; border: 1px solid #32343A; border-radius: 10px; padding: 7px 12px; }
        QPushButton:hover { background: #262A30; }
        QLineEdit, QSpinBox, QDoubleSpinBox, QDateEdit, QTimeEdit {
            background: #191B1E; border: 1px solid #303238; border-radius: 8px; padding: 6px 8px;
        }
        QTableWidget { background: #141519; gridline-color: #2B2D33;
                       selection-background-color: #2E3138; selection-color: #FFFFFF; }
        QHeaderView::section { background: #1B1C1F; color: #EDEDED; border: 1px solid #2A2B2E; padding: 6px; }
        QGroupBox { border: 1px solid #2A2B2E; border-radius: 8px; margin-top: 16px; }
        QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; }
    """)

    w = MainWindow()
    w.show()
    sys.exit(app.exec())
