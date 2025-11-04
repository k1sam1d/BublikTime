from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QCalendarWidget, QTableWidget,
    QTableWidgetItem, QHeaderView, QPushButton, QDialog, QLineEdit, QDateEdit,
    QTimeEdit, QMessageBox
)
from PySide6.QtCore import QDate, Qt

from delegates import CenterCheckDelegate


class CalendarTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.updating = False
        self.all_tasks = []
        self.day_tasks = []

        main_layout = QHBoxLayout(self)
        left_layout = QVBoxLayout()
        right_layout = QVBoxLayout()
        main_layout.addLayout(left_layout, 1)
        main_layout.addLayout(right_layout, 1)

        self.calendar = QCalendarWidget()
        left_layout.addWidget(self.calendar)

        left_bottom_group = QVBoxLayout()
        left_layout.addLayout(left_bottom_group)
        left_label = QLabel("Задачи на выбранную дату")
        left_bottom_group.addWidget(left_label)

        self.day_table = QTableWidget()
        self.day_table.setColumnCount(4)
        self.day_table.setHorizontalHeaderLabels(["Наименование", "Время", "Выполнено", "Дедлайн"])
        self.day_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        left_bottom_group.addWidget(self.day_table)

        right_label = QLabel("Все задачи")
        right_layout.addWidget(right_label)

        self.all_table = QTableWidget()
        self.all_table.setColumnCount(5)
        self.all_table.setHorizontalHeaderLabels(["Наименование", "Дата", "Время", "Выполнено", "Дедлайн"])
        self.all_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        right_layout.addWidget(self.all_table)

        btn_layout = QHBoxLayout()
        self.add_btn = QPushButton("Добавить")
        self.del_btn = QPushButton("Удалить")
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.del_btn)
        right_layout.addLayout(btn_layout)

        #self.day_table.setItemDelegateForColumn(2, CenterCheckDelegate(self.day_table))
        #self.all_table.setItemDelegateForColumn(3, CenterCheckDelegate(self.all_table))

        self.calendar.selectionChanged.connect(self.on_date_changed)
        self.add_btn.clicked.connect(self.add_task_dialog)
        self.del_btn.clicked.connect(self.delete_task)
        self.day_table.cellClicked.connect(self.day_cell_clicked)
        self.all_table.cellClicked.connect(self.all_cell_clicked)

        self.load_all_tasks()
        self.load_day_tasks()

    def calc_deadline(self, date_str):
        if not date_str:
            return ""
        task_date = QDate.fromString(date_str, "yyyy-MM-dd")
        if not task_date.isValid():
            return ""
        today = QDate.currentDate()
        days = today.daysTo(task_date)
        if days > 0:
            return f"Через {days} дн."
        if days == 0:
            return "Сегодня"
        return f"Просрочено на {abs(days)} дн."

    def on_date_changed(self):
        self.load_day_tasks()

    def load_all_tasks(self):
        self.updating = True
        self.all_tasks = list(self.db.get_all_tasks())
        self.all_table.setRowCount(0)
        for row in self.all_tasks:
            r = self.all_table.rowCount()
            self.all_table.insertRow(r)

            title_item = QTableWidgetItem(row["title"] or "")
            title_item.setFlags(title_item.flags() & ~Qt.ItemIsEditable)
            self.all_table.setItem(r, 0, title_item)

            date_item = QTableWidgetItem(row["date"] or "")
            date_item.setFlags(date_item.flags() & ~Qt.ItemIsEditable)
            self.all_table.setItem(r, 1, date_item)

            time_item = QTableWidgetItem(row["time"] or "")
            time_item.setFlags(time_item.flags() & ~Qt.ItemIsEditable)
            self.all_table.setItem(r, 2, time_item)

            done_item = QTableWidgetItem("✔" if row["done"] else "")
            done_item.setTextAlignment(Qt.AlignCenter)
            done_item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.all_table.setItem(r, 3, done_item)

            deadline_item = QTableWidgetItem(self.calc_deadline(row["date"] or ""))
            deadline_item.setFlags(deadline_item.flags() & ~Qt.ItemIsEditable)
            self.all_table.setItem(r, 4, deadline_item)

        self.updating = False

    def load_day_tasks(self):
        self.updating = True
        date_str = self.calendar.selectedDate().toString("yyyy-MM-dd")
        self.day_tasks = list(self.db.get_tasks_for_date(date_str))
        self.day_table.setRowCount(0)
        for row in self.day_tasks:
            r = self.day_table.rowCount()
            self.day_table.insertRow(r)

            title_item = QTableWidgetItem(row["title"] or "")
            title_item.setFlags(title_item.flags() & ~Qt.ItemIsEditable)
            self.day_table.setItem(r, 0, title_item)

            time_item = QTableWidgetItem(row["time"] or "")
            time_item.setFlags(time_item.flags() & ~Qt.ItemIsEditable)
            self.day_table.setItem(r, 1, time_item)

            done_item = QTableWidgetItem("✔" if row["done"] else "")
            done_item.setTextAlignment(Qt.AlignCenter)
            done_item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.day_table.setItem(r, 2, done_item)

            deadline_item = QTableWidgetItem(self.calc_deadline(row["date"] or ""))
            deadline_item.setFlags(deadline_item.flags() & ~Qt.ItemIsEditable)
            self.day_table.setItem(r, 3, deadline_item)

        self.updating = False

    def add_task_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Добавить задачу")
        layout = QVBoxLayout(dialog)

        title_label = QLabel("Наименование:")
        title_edit = QLineEdit()
        date_label = QLabel("Дата:")
        date_edit = QDateEdit()
        date_edit.setCalendarPopup(True)
        date_edit.setDate(self.calendar.selectedDate())
        time_label = QLabel("Время:")
        time_edit = QTimeEdit()

        layout.addWidget(title_label)
        layout.addWidget(title_edit)
        layout.addWidget(date_label)
        layout.addWidget(date_edit)
        layout.addWidget(time_label)
        layout.addWidget(time_edit)

        btn_layout = QHBoxLayout()
        ok_btn = QPushButton("Сохранить")
        cancel_btn = QPushButton("Отмена")
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        ok_btn.clicked.connect(lambda: self.save_new_task(dialog, title_edit, date_edit, time_edit))
        cancel_btn.clicked.connect(dialog.reject)

        dialog.exec()

    def save_new_task(self, dialog, title_edit, date_edit, time_edit):
        title = title_edit.text().strip()
        if not title:
            QMessageBox.warning(self, "Ошибка", "Название задачи не может быть пустым.")
            return
        date_str = date_edit.date().toString("yyyy-MM-dd")
        time_str = time_edit.time().toString("HH:mm")
        self.db.add_task(title, date_str, time_str)
        dialog.accept()
        self.load_all_tasks()
        self.load_day_tasks()

    def delete_task(self):
        row = self.all_table.currentRow()
        if row < 0 or row >= len(self.all_tasks):
            return
        title = self.all_tasks[row]["title"] or ""
        reply = QMessageBox.question(self, "Удалить", f"Удалить задачу: {title}?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            task_id = self.all_tasks[row]["id"]
            self.db.delete_task(task_id)
            self.load_all_tasks()
            self.load_day_tasks()

    def all_cell_clicked(self, row, column):
        if column != 3:
            return
        if row < 0 or row >= len(self.all_tasks):
            return

        task = self.all_tasks[row]
        # текущее состояние берём из БД
        new_done = 0 if task["done"] else 1

        self.db.update_task_done_group(
            task["title"] or "",
            task["date"] or "",
            task["time"] or "",
            new_done
        )

        self.load_all_tasks()
        self.load_day_tasks()

    def day_cell_clicked(self, row, column):
        if column != 2:
            return
        if row < 0 or row >= len(self.day_tasks):
            return

        task = self.day_tasks[row]
        new_done = 0 if task["done"] else 1

        self.db.update_task_done_group(
            task["title"] or "",
            task["date"] or "",
            task["time"] or "",
            new_done
        )

        self.load_all_tasks()
        self.load_day_tasks()