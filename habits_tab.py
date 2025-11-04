from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QColorDialog, QLineEdit, QDialog
from PySide6.QtGui import QColor

class HabitsTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        layout = QVBoxLayout(self)

        self.habits_table = QTableWidget()
        self.habits_table.setColumnCount(3)
        self.habits_table.setHorizontalHeaderLabels(["Название", "Заметки", "Цвет"])
        self.habits_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.habits_table)

        btn_layout = QHBoxLayout()
        self.add_habit_btn = QPushButton("Добавить")
        self.del_habit_btn = QPushButton("Удалить")
        btn_layout.addWidget(self.add_habit_btn)
        btn_layout.addWidget(self.del_habit_btn)
        layout.addLayout(btn_layout)

        self.add_habit_btn.clicked.connect(self.add_habit)
        self.del_habit_btn.clicked.connect(self.delete_habit)

        self.load_habits()

    def load_habits(self):
        habits = self.db.get_habits()
        self.habits_table.setRowCount(0)
        for row in habits:
            row_position = self.habits_table.rowCount()
            self.habits_table.insertRow(row_position)
            self.habits_table.setItem(row_position, 0, QTableWidgetItem(row["name"]))
            self.habits_table.setItem(row_position, 1, QTableWidgetItem(row["notes"]))
            color_item = QTableWidgetItem()
            color_item.setBackground(QColor(row["color"]) if row["color"] else QColor(255, 255, 255))
            self.habits_table.setItem(row_position, 2, color_item)

    def add_habit(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Добавить привычку")
        d_layout = QVBoxLayout(dialog)
        name_input = QLineEdit()
        name_input.setPlaceholderText("Название")
        notes_input = QLineEdit()
        notes_input.setPlaceholderText("Заметки")
        color_btn = QPushButton("Выбрать цвет")
        selected_color = QColor(255, 255, 255)
        def choose_color():
            nonlocal selected_color
            color = QColorDialog.getColor()
            if color.isValid():
                selected_color = color
                color_btn.setStyleSheet(f"background-color: {color.name()}")
        color_btn.clicked.connect(choose_color)
        save_btn = QPushButton("Сохранить")
        cancel_btn = QPushButton("Отмена")
        d_layout.addWidget(name_input)
        d_layout.addWidget(notes_input)
        d_layout.addWidget(color_btn)
        btn_box = QHBoxLayout()
        btn_box.addWidget(save_btn)
        btn_box.addWidget(cancel_btn)
        d_layout.addLayout(btn_box)

        save_btn.clicked.connect(lambda: self.save_habit(dialog, name_input, notes_input, selected_color))
        cancel_btn.clicked.connect(dialog.close)

        dialog.exec()

    def save_habit(self, dialog, name_input, notes_input, color):
        name = name_input.text()
        notes = notes_input.text()
        color_name = color.name()
        if name:
            self.db.add_habit(name, notes, color_name)
            dialog.close()
            self.load_habits()
        else:
            QMessageBox.warning(self, "Ошибка", "Название не может быть пустым.")

    def delete_habit(self):
        selected = self.habits_table.currentRow()
        if selected >= 0:
            name = self.habits_table.item(selected, 0).text()
            reply = QMessageBox.question(self, 'Удалить', f'Удалить привычку: {name}?', QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                habit_id = self.db.get_habits()[selected]["id"]
                self.db.delete_habit(habit_id)
                self.load_habits()
