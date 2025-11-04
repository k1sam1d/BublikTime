from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QGroupBox, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox
)
from PySide6.QtCore import Qt


class BudgetTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.updating = False

        root = QVBoxLayout(self)
        grid = QGridLayout()
        root.addLayout(grid)

        # ---- ДОХОДЫ ----
        self.income_group = QGroupBox("Доходы")
        income_layout = QVBoxLayout(self.income_group)

        self.income_table = QTableWidget()
        self.income_table.setColumnCount(2)
        self.income_table.setHorizontalHeaderLabels(["Организация", "Сумма"])
        self.income_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        income_layout.addWidget(self.income_table)

        inc_btns = QHBoxLayout()
        self.income_add_btn = QPushButton("Добавить")
        self.income_del_btn = QPushButton("Удалить")
        inc_btns.addWidget(self.income_add_btn)
        inc_btns.addWidget(self.income_del_btn)
        income_layout.addLayout(inc_btns)

        self.income_total_label = QLabel("Итог: 0")
        income_layout.addWidget(self.income_total_label)

        grid.addWidget(self.income_group, 0, 0)

        # ---- ПЛАНИРУЕМЫЕ РАСХОДЫ ----
        self.plan_group = QGroupBox("Планируемые расходы")
        plan_layout = QVBoxLayout(self.plan_group)

        self.plan_table = QTableWidget()
        self.plan_table.setColumnCount(4)
        self.plan_table.setHorizontalHeaderLabels(["Наименование", "Сумма", "Выполнено", "Остаток"])
        self.plan_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        plan_layout.addWidget(self.plan_table)

        plan_btns = QHBoxLayout()
        self.plan_add_btn = QPushButton("Добавить")
        self.plan_del_btn = QPushButton("Удалить")
        plan_btns.addWidget(self.plan_add_btn)
        plan_btns.addWidget(self.plan_del_btn)
        plan_layout.addLayout(plan_btns)

        self.plan_total_label = QLabel("Итог по плану: 0")
        self.plan_rest_label = QLabel("Итог остатка: 0")
        plan_layout.addWidget(self.plan_total_label)
        plan_layout.addWidget(self.plan_rest_label)

        grid.addWidget(self.plan_group, 0, 1)

        # ---- ФАКТИЧЕСКИЕ ТРАТЫ ----
        self.actual_group = QGroupBox("Фактические траты")
        actual_layout = QVBoxLayout(self.actual_group)

        self.actual_table = QTableWidget()
        self.actual_table.setColumnCount(3)
        self.actual_table.setHorizontalHeaderLabels(["Наименование", "План", "Факт"])
        self.actual_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        actual_layout.addWidget(self.actual_table)

        act_btns = QHBoxLayout()
        self.actual_add_btn = QPushButton("Добавить")
        self.actual_del_btn = QPushButton("Удалить")
        act_btns.addWidget(self.actual_add_btn)
        act_btns.addWidget(self.actual_del_btn)
        actual_layout.addLayout(act_btns)

        self.actual_plan_total_label = QLabel("Итог план: 0")
        self.actual_fact_total_label = QLabel("Итог факт: 0")
        actual_layout.addWidget(self.actual_plan_total_label)
        actual_layout.addWidget(self.actual_fact_total_label)

        grid.addWidget(self.actual_group, 0, 2, 2, 1)

        # ---- НАКОПЛЕНИЯ ----
        self.save_group = QGroupBox("Накопления")
        save_layout = QVBoxLayout(self.save_group)

        self.save_table = QTableWidget()
        self.save_table.setColumnCount(2)
        self.save_table.setHorizontalHeaderLabels(["Наименование", "Сумма"])
        self.save_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        save_layout.addWidget(self.save_table)

        save_btns = QHBoxLayout()
        self.save_add_btn = QPushButton("Добавить")
        self.save_del_btn = QPushButton("Удалить")
        save_btns.addWidget(self.save_add_btn)
        save_btns.addWidget(self.save_del_btn)
        save_layout.addLayout(save_btns)

        self.save_total_label = QLabel("Итог: 0")
        save_layout.addWidget(self.save_total_label)

        grid.addWidget(self.save_group, 1, 0, 1, 2)

        # ---- ИТОГО МЕСЯЦ ----
        bottom_layout = QHBoxLayout()
        self.month_rest_label = QLabel("Остаток на конец месяца: 0")
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.month_rest_label)
        bottom_layout.addStretch()
        root.addLayout(bottom_layout)

        # Сигналы
        self.income_add_btn.clicked.connect(self.add_income_row)
        self.income_del_btn.clicked.connect(self.delete_income_row)
        self.plan_add_btn.clicked.connect(self.add_plan_row)
        self.plan_del_btn.clicked.connect(self.delete_plan_row)
        self.actual_add_btn.clicked.connect(self.add_actual_row)
        self.actual_del_btn.clicked.connect(self.delete_actual_row)
        self.save_add_btn.clicked.connect(self.add_save_row)
        self.save_del_btn.clicked.connect(self.delete_save_row)

        self.income_table.cellChanged.connect(self.income_cell_changed)
        self.plan_table.cellChanged.connect(self.plan_cell_changed)
        self.actual_table.cellChanged.connect(self.actual_cell_changed)
        self.save_table.cellChanged.connect(self.save_cell_changed)

        self.plan_table.cellClicked.connect(self.plan_cell_clicked)

        self.load_all()

    # -------- ЗАГРУЗКА ДАННЫХ --------
    def load_all(self):
        self.updating = True
        self.load_income()
        self.load_planned()
        self.load_actual()
        self.load_savings()
        self.updating = False
        self.update_totals()

    def load_income(self):
        rows = self.db.get_income_sources()
        self.income_table.setRowCount(0)
        for r in rows:
            row = self.income_table.rowCount()
            self.income_table.insertRow(row)
            self.income_table.setItem(row, 0, QTableWidgetItem(r["name"] or ""))
            self.income_table.setItem(row, 1, QTableWidgetItem(str(r["amount"] or 0)))

    def load_planned(self):
        rows = self.db.get_planned_expenses()
        actual = self.db.get_actual_expenses()
        actual_map = {}
        for a in actual:
            name = a["name"] or ""
            actual_map[name] = actual_map.get(name, 0) + (a["amount"] or 0)

        self.plan_table.setRowCount(0)
        for r in rows:
            row = self.plan_table.rowCount()
            self.plan_table.insertRow(row)

            self.plan_table.setItem(row, 0, QTableWidgetItem(r["name"] or ""))
            self.plan_table.setItem(row, 1, QTableWidgetItem(str(r["amount"] or 0)))

            done_item = QTableWidgetItem("✔" if r["done"] else "")
            done_item.setTextAlignment(Qt.AlignCenter)
            done_item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.plan_table.setItem(row, 2, done_item)

            plan_val = float(r["amount"] or 0)
            used = float(actual_map.get(r["name"] or "", 0))
            rest_val = max(plan_val - used, 0)
            rest_item = QTableWidgetItem(str(rest_val))
            rest_item.setFlags(rest_item.flags() & ~Qt.ItemIsEditable)
            self.plan_table.setItem(row, 3, rest_item)

    def reload_planned(self):
        self.updating = True
        self.load_planned()
        self.updating = False

    def load_actual(self):
        rows = self.db.get_actual_expenses()
        plans = self.db.get_planned_expenses()
        plan_map = {}
        for p in plans:
            plan_map[p["name"] or ""] = plan_map.get(p["name"] or "", 0) + (p["amount"] or 0)

        self.actual_table.setRowCount(0)
        for r in rows:
            row = self.actual_table.rowCount()
            self.actual_table.insertRow(row)

            name = r["name"] or ""
            self.actual_table.setItem(row, 0, QTableWidgetItem(name))

            plan_item = QTableWidgetItem(str(plan_map.get(name, 0)))
            plan_item.setFlags(plan_item.flags() & ~Qt.ItemIsEditable)
            self.actual_table.setItem(row, 1, plan_item)

            self.actual_table.setItem(row, 2, QTableWidgetItem(str(r["amount"] or 0)))

    def load_savings(self):
        rows = self.db.get_savings()
        self.save_table.setRowCount(0)
        for r in rows:
            row = self.save_table.rowCount()
            self.save_table.insertRow(row)
            self.save_table.setItem(row, 0, QTableWidgetItem(r["name"] or ""))
            self.save_table.setItem(row, 1, QTableWidgetItem(str(r["amount"] or 0)))

    # -------- ДОБАВЛЕНИЕ / УДАЛЕНИЕ --------
    def add_income_row(self):
        self.db.add_income_source("", 0)
        self.load_all()

    def delete_income_row(self):
        row = self.income_table.currentRow()
        if row >= 0:
            reply = QMessageBox.question(self, "Удалить", "Удалить источник дохода?",
                                         QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                rows = self.db.get_income_sources()
                if row < len(rows):
                    self.db.delete_income_source(rows[row]["id"])
                    self.load_all()

    def add_plan_row(self):
        self.db.add_planned_expense("", 0, 0)
        self.load_all()

    def delete_plan_row(self):
        row = self.plan_table.currentRow()
        if row >= 0:
            reply = QMessageBox.question(self, "Удалить", "Удалить планируемый расход?",
                                         QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                rows = self.db.get_planned_expenses()
                if row < len(rows):
                    self.db.delete_planned_expense(rows[row]["id"])
                    self.load_all()

    def add_actual_row(self):
        self.db.add_actual_expense("", 0)
        self.load_all()

    def delete_actual_row(self):
        row = self.actual_table.currentRow()
        if row >= 0:
            reply = QMessageBox.question(self, "Удалить", "Удалить запись фактического расхода?",
                                         QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                rows = self.db.get_actual_expenses()
                if row < len(rows):
                    self.db.delete_actual_expense(rows[row]["id"])
                    self.load_all()

    def add_save_row(self):
        self.db.add_saving("", 0)
        self.load_all()

    def delete_save_row(self):
        row = self.save_table.currentRow()
        if row >= 0:
            reply = QMessageBox.question(self, "Удалить", "Удалить накопление?",
                                         QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                rows = self.db.get_savings()
                if row < len(rows):
                    self.db.delete_saving(rows[row]["id"])
                    self.load_all()

    # -------- РЕДАКТИРОВАНИЕ ЯЧЕЕК --------
    def income_cell_changed(self, row, column):
        if self.updating:
            return
        rows = self.db.get_income_sources()
        if row >= len(rows):
            return

        name_item = self.income_table.item(row, 0)
        amount_item = self.income_table.item(row, 1)

        name = name_item.text() if name_item else ""
        try:
            amount = float(amount_item.text()) if amount_item and amount_item.text() else 0
        except Exception:
            amount = 0
            if amount_item:
                amount_item.setText("0")

        self.db.update_income_source(rows[row]["id"], name, amount)
        self.update_totals()

    def plan_cell_clicked(self, row, column):
        if column != 2:
            return

        rows = self.db.get_planned_expenses()
        if row < 0 or row >= len(rows):
            return

        item = self.plan_table.item(row, column)
        current_text = item.text() if item else ""
        new_done = 0 if current_text == "✔" else 1

        if item:
            item.setText("✔" if new_done else "")
            item.setTextAlignment(Qt.AlignCenter)

        name_item = self.plan_table.item(row, 0)
        amount_item = self.plan_table.item(row, 1)

        name = name_item.text() if name_item else ""
        try:
            amount = float(amount_item.text()) if amount_item and amount_item.text() else 0
        except Exception:
            amount = 0
            if amount_item:
                amount_item.setText("0")

        self.db.update_planned_expense(rows[row]["id"], name, amount, new_done)
        self.reload_planned()
        self.update_totals()

    def plan_cell_changed(self, row, column):
        if self.updating or column == 2:
            return
        rows = self.db.get_planned_expenses()
        if row >= len(rows):
            return

        name_item = self.plan_table.item(row, 0)
        amount_item = self.plan_table.item(row, 1)
        done_item = self.plan_table.item(row, 2)

        name = name_item.text() if name_item else ""
        try:
            amount = float(amount_item.text()) if amount_item and amount_item.text() else 0
        except Exception:
            amount = 0
            if amount_item:
                amount_item.setText("0")

        done = 1 if (done_item and done_item.text() == "✔") else 0

        self.db.update_planned_expense(rows[row]["id"], name, amount, done)
        self.reload_planned()
        self.update_totals()

    def actual_cell_changed(self, row, column):
        if self.updating:
            return
        rows = self.db.get_actual_expenses()
        if row >= len(rows):
            return

        name_item = self.actual_table.item(row, 0)
        fact_item = self.actual_table.item(row, 2)

        name = name_item.text() if name_item else ""
        try:
            amount = float(fact_item.text()) if fact_item and fact_item.text() else 0
        except Exception:
            amount = 0
            if fact_item:
                fact_item.setText("0")

        self.db.update_actual_expense(rows[row]["id"], name, amount)
        self.reload_planned()
        self.update_totals()

    def save_cell_changed(self, row, column):
        if self.updating:
            return
        rows = self.db.get_savings()
        if row >= len(rows):
            return

        name_item = self.save_table.item(row, 0)
        amount_item = self.save_table.item(row, 1)

        name = name_item.text() if name_item else ""
        try:
            amount = float(amount_item.text()) if amount_item and amount_item.text() else 0
        except Exception:
            amount = 0
            if amount_item:
                amount_item.setText("0")

        self.db.update_saving(rows[row]["id"], name, amount)
        self.update_totals()

    # -------- ПЕРЕСЧЁТ ИТОГОВ --------
    def update_totals(self):
        incomes = self.db.get_income_sources()
        income_total = sum([(r["amount"] or 0) for r in incomes])
        self.income_total_label.setText(f"Итог: {income_total:.2f}")

        plans = self.db.get_planned_expenses()
        plan_total = sum([(r["amount"] or 0) for r in plans])

        actual = self.db.get_actual_expenses()
        actual_map = {}
        for a in actual:
            name = a["name"] or ""
            actual_map[name] = actual_map.get(name, 0) + (a["amount"] or 0)

        rest_total = 0
        for r in plans:
            plan_val = float(r["amount"] or 0)
            used = float(actual_map.get(r["name"] or "", 0))
            rest_total += max(plan_val - used, 0)

        self.plan_total_label.setText(f"Итог по плану: {plan_total:.2f}")
        self.plan_rest_label.setText(f"Итог остатка: {rest_total:.2f}")

        plan_map = {}
        for p in plans:
            plan_map[p["name"] or ""] = plan_map.get(p["name"] or "", 0) + (p["amount"] or 0)

        fact_total = sum([(r["amount"] or 0) for r in actual])
        plan_total_for_actual = 0
        for r in actual:
            name = r["name"] or ""
            plan_total_for_actual += plan_map.get(name, 0)

        self.actual_plan_total_label.setText(f"Итог план: {plan_total_for_actual:.2f}")
        self.actual_fact_total_label.setText(f"Итог факт: {fact_total:.2f}")

        savings = self.db.get_savings()
        save_total = sum([(r["amount"] or 0) for r in savings])
        self.save_total_label.setText(f"Итог: {save_total:.2f}")

        month_rest = income_total - fact_total - save_total
        self.month_rest_label.setText(f"Остаток на конец месяца: {month_rest:.2f}")
