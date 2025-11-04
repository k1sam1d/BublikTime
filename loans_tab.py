import math
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QAbstractItemView

class LoansTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.updating = False

        layout = QVBoxLayout(self)

        self.loans_table = QTableWidget()
        self.loans_table.setColumnCount(5)
        self.loans_table.setHorizontalHeaderLabels(["Первоначальная", "Уплачено", "Остаток", "Платеж в мес.", "Месяцев"])
        self.loans_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.loans_table.setEditTriggers(QAbstractItemView.AllEditTriggers)
        layout.addWidget(self.loans_table)

        btn_layout = QHBoxLayout()
        self.add_loan_btn = QPushButton("Добавить")
        self.del_loan_btn = QPushButton("Удалить")
        btn_layout.addWidget(self.add_loan_btn)
        btn_layout.addWidget(self.del_loan_btn)
        layout.addLayout(btn_layout)

        self.add_loan_btn.clicked.connect(self.add_loan)
        self.del_loan_btn.clicked.connect(self.delete_loan)
        self.loans_table.cellChanged.connect(self.cell_changed)

        self.load_loans()

    def load_loans(self):
        self.updating = True
        loans = self.db.get_loans()
        self.loans_table.setRowCount(0)
        for row in loans:
            r = self.loans_table.rowCount()
            self.loans_table.insertRow(r)
            initial = float(row["initial"])
            paid = float(row["paid"])
            monthly = float(row["monthly"])
            remaining = max(initial - paid, 0.0)
            months_left = int(math.ceil(remaining / monthly)) if monthly > 0 and remaining > 0 else 0

            self.loans_table.setItem(r, 0, QTableWidgetItem(str(initial)))
            self.loans_table.setItem(r, 1, QTableWidgetItem(str(paid)))
            rem_item = QTableWidgetItem(str(remaining))
            rem_item.setFlags(rem_item.flags() & ~Qt.ItemIsEditable)
            self.loans_table.setItem(r, 2, rem_item)
            self.loans_table.setItem(r, 3, QTableWidgetItem(str(monthly)))
            months_item = QTableWidgetItem(str(months_left))
            months_item.setFlags(months_item.flags() & ~Qt.ItemIsEditable)
            self.loans_table.setItem(r, 4, months_item)
        self.updating = False

    def add_loan(self):
        self.db.add_loan(0, 0, 0, 0)
        self.load_loans()

    def delete_loan(self):
        row = self.loans_table.currentRow()
        if row >= 0:
            reply = QMessageBox.question(self, "Удалить", "Удалить запись?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                loan_id = self.db.get_loans()[row]["id"]
                self.db.delete_loan(loan_id)
                self.load_loans()

    def cell_changed(self, row, column):
        if self.updating:
            return
        try:
            data = self.db.get_loans()
            if row >= len(data):
                return
            loan_id = data[row]["id"]
            initial = float(self._safe_get(row, 0))
            paid = float(self._safe_get(row, 1))
            monthly = float(self._safe_get(row, 3))
            remaining = max(initial - paid, 0.0)
            months_left = int(math.ceil(remaining / monthly)) if monthly > 0 and remaining > 0 else 0
            self.updating = True
            rem_item = self.loans_table.item(row, 2)
            if rem_item is None:
                rem_item = QTableWidgetItem()
                self.loans_table.setItem(row, 2, rem_item)
            rem_item.setText(str(remaining))
            months_item = self.loans_table.item(row, 4)
            if months_item is None:
                months_item = QTableWidgetItem()
                self.loans_table.setItem(row, 4, months_item)
            months_item.setText(str(months_left))
            self.updating = False
            self.db.add_loan(0,0,0,0)
            self.db.delete_loan(self.db.get_loans()[-1]["id"])
            c = self.db.conn.cursor()
            c.execute("UPDATE loans SET initial=?, paid=?, monthly=?, months_left=? WHERE id=?", (initial, paid, monthly, months_left, loan_id))
            self.db.conn.commit()
        except Exception:
            pass

    def _safe_get(self, row, col):
        item = self.loans_table.item(row, col)
        return item.text() if item else "0"
