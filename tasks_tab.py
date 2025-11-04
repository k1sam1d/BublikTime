from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QDialog, QLabel, QLineEdit, QDateEdit, QTimeEdit, QMessageBox
from PySide6.QtCore import QDate, QTime

class TasksTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        layout = QVBoxLayout(self)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Название", "Дата", "Время"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        self.add_btn = QPushButton("Добавить")
        self.del_btn = QPushButton("Удалить")
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.del_btn)
        layout.addLayout(btn_layout)

        self.add_btn.clicked.connect(self.add_task)
        self.del_btn.clicked.connect(self.delete_task)

        self.load_tasks()

    def load_tasks(self):
        today_str = QDate.currentDate().toString("yyyy-MM-dd")
        tasks = self.db.get_tasks_for_date(today_str)
        self.table.setRowCount(0)
        for row in tasks:
            row_position = self.table.rowCount()
            self.table.insertRow(row_position)
            self.table.setItem(row_position, 0, QTableWidgetItem(row["title"]))
            self.table.setItem(row_position, 1, QTableWidgetItem(row["date"]))
            self.table.setItem(row_position, 2, QTableWidgetItem(row["time"]))

    def add_task(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Добавить задачу")
        dlg_layout = QVBoxLayout(dialog)

        title_label = QLabel("Название:")
        title_input = QLineEdit()
        date_label = QLabel("Дата:")
        date_input = QDateEdit()
        date_input.setCalendarPopup(True)
        date_input.setDate(QDate.currentDate())
        time_label = QLabel("Время:")
        time_input = QTimeEdit()
        time_input.setTime(QTime.currentTime())

        dlg_layout.addWidget(title_label)
        dlg_layout.addWidget(title_input)
        dlg_layout.addWidget(date_label)
        dlg_layout.addWidget(date_input)
        dlg_layout.addWidget(time_label)
        dlg_layout.addWidget(time_input)

        btn_box = QHBoxLayout()
        save_btn = QPushButton("Сохранить")
        cancel_btn = QPushButton("Отмена")
        btn_box.addWidget(save_btn)
        btn_box.addWidget(cancel_btn)
        dlg_layout.addLayout(btn_box)

        save_btn.clicked.connect(lambda: self.save_task(dialog, title_input, date_input, time_input))
        cancel_btn.clicked.connect(dialog.close)

        dialog.exec()

    def save_task(self, dialog, title_input, date_input, time_input):
        title = title_input.text()
        date = date_input.date().toString("yyyy-MM-dd")
        time = time_input.time().toString("HH:mm")
        if title:
            self.db.add_task(title, date, time)
            dialog.close()
            self.load_tasks()
        else:
            QMessageBox.warning(self, "Ошибка", "Название задачи не может быть пустым.")

    def delete_task(self):
        selected = self.table.currentRow()
        if selected >= 0:
            task_title = self.table.item(selected, 0).text()
            reply = QMessageBox.question(self, 'Удалить', f'Удалить задачу: {task_title}?', QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                today_str = QDate.currentDate().toString("yyyy-MM-dd")
                tasks = self.db.get_tasks_for_date(today_str)
                task_id = tasks[selected]["id"]
                self.db.delete_task(task_id)
                self.load_tasks()
