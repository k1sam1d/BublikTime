import os
import sqlite3
from datetime import date

class Database:
    def __init__(self, db_name="app.db"):
        base_dir = os.path.join(os.path.expanduser("~"), "AppData", "Local", "Tapassk")
        if not os.path.exists(base_dir):
            os.makedirs(base_dir, exist_ok=True)
        db_path = os.path.join(base_dir, db_name)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.create_tables()

    def create_tables(self):
        c = self.conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT,
                date TEXT,
                time TEXT,
                done INTEGER DEFAULT 0
            )""")
        try:
            c.execute("ALTER TABLE tasks ADD COLUMN done INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass
        c.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY,
                name TEXT,
                cost REAL
            )""")
        c.execute("""
            CREATE TABLE IF NOT EXISTS budget (
                id INTEGER PRIMARY KEY,
                income REAL
            )""")
        c.execute("""
            CREATE TABLE IF NOT EXISTS loans (
                id INTEGER PRIMARY KEY,
                initial REAL,
                paid REAL,
                monthly REAL,
                months_left INTEGER
            )""")
        c.execute("""
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY,
                name TEXT,
                notes TEXT,
                color TEXT
            )""")
        c.execute("INSERT OR IGNORE INTO budget (id, income) VALUES (1, 0)")
        c.execute("""
            CREATE TABLE IF NOT EXISTS income_sources (
                id INTEGER PRIMARY KEY,
                name TEXT,
                amount REAL
            )""")
        c.execute("""
            CREATE TABLE IF NOT EXISTS planned_expenses (
                id INTEGER PRIMARY KEY,
                name TEXT,
                amount REAL,
                done INTEGER
            )""")
        c.execute("""
            CREATE TABLE IF NOT EXISTS actual_expenses (
                id INTEGER PRIMARY KEY,
                name TEXT,
                amount REAL
            )""")
        c.execute("""
            CREATE TABLE IF NOT EXISTS savings (
                id INTEGER PRIMARY KEY,
                name TEXT,
                amount REAL
            )""")
        self.conn.commit()

    def add_task(self, title, date, time):
        c = self.conn.cursor()
        c.execute("INSERT INTO tasks (title, date, time, done) VALUES (?, ?, ?, 0)", (title, date, time))
        self.conn.commit()

    def delete_task(self, task_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        self.conn.commit()

    def get_tasks_for_date(self, date_str):
        c = self.conn.cursor()
        c.execute("SELECT * FROM tasks WHERE date=? ORDER BY time", (date_str,))
        return c.fetchall()

    def get_tasks_for_today(self):
        today = date.today().isoformat()
        return self.get_tasks_for_date(today)

    def get_all_tasks(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM tasks ORDER BY date, time")
        return c.fetchall()

    def update_task_done(self, task_id, done):
        c = self.conn.cursor()
        c.execute("UPDATE tasks SET done=? WHERE id=?", (done, task_id))
        self.conn.commit()

    def update_task_done_group(self, title, date_str, time_str, done):
        c = self.conn.cursor()
        c.execute(
            "UPDATE tasks SET done=? WHERE title=? AND date=? AND time=?",
            (done, title, date_str, time_str)
        )
        self.conn.commit()

    def set_income(self, amount):
        c = self.conn.cursor()
        c.execute("UPDATE budget SET income=? WHERE id=1", (amount,))
        self.conn.commit()

    def get_income(self):
        c = self.conn.cursor()
        c.execute("SELECT income FROM budget WHERE id=1")
        row = c.fetchone()
        return row["income"] if row else 0

    def add_expense(self, name, cost):
        c = self.conn.cursor()
        c.execute("INSERT INTO expenses (name, cost) VALUES (?, ?)", (name, cost))
        self.conn.commit()

    def delete_expense(self, expense_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
        self.conn.commit()

    def get_expenses(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM expenses")
        return c.fetchall()

    def add_loan(self, initial, paid, monthly, months_left):
        c = self.conn.cursor()
        c.execute("INSERT INTO loans (initial, paid, monthly, months_left) VALUES (?, ?, ?, ?)", (initial, paid, monthly, months_left))
        self.conn.commit()

    def delete_loan(self, loan_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM loans WHERE id=?", (loan_id,))
        self.conn.commit()

    def get_loans(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM loans")
        return c.fetchall()

    def add_habit(self, name, notes, color):
        c = self.conn.cursor()
        c.execute("INSERT INTO habits (name, notes, color) VALUES (?, ?, ?)", (name, notes, color))
        self.conn.commit()

    def delete_habit(self, habit_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM habits WHERE id=?", (habit_id,))
        self.conn.commit()

    def get_habits(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM habits")
        return c.fetchall()

    def add_income_source(self, name, amount):
        c = self.conn.cursor()
        c.execute("INSERT INTO income_sources (name, amount) VALUES (?, ?)", (name, amount))
        self.conn.commit()

    def get_income_sources(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM income_sources")
        return c.fetchall()

    def update_income_source(self, source_id, name, amount):
        c = self.conn.cursor()
        c.execute("UPDATE income_sources SET name=?, amount=? WHERE id=?", (name, amount, source_id))
        self.conn.commit()

    def delete_income_source(self, source_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM income_sources WHERE id=?", (source_id,))
        self.conn.commit()

    def add_planned_expense(self, name, amount, done=0):
        c = self.conn.cursor()
        c.execute("INSERT INTO planned_expenses (name, amount, done) VALUES (?, ?, ?)", (name, amount, done))
        self.conn.commit()

    def get_planned_expenses(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM planned_expenses")
        return c.fetchall()

    def update_planned_expense(self, exp_id, name, amount, done):
        c = self.conn.cursor()
        c.execute("UPDATE planned_expenses SET name=?, amount=?, done=? WHERE id=?", (name, amount, done, exp_id))
        self.conn.commit()

    def delete_planned_expense(self, exp_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM planned_expenses WHERE id=?", (exp_id,))
        self.conn.commit()

    def add_actual_expense(self, name, amount):
        c = self.conn.cursor()
        c.execute("INSERT INTO actual_expenses (name, amount) VALUES (?, ?)", (name, amount))
        self.conn.commit()

    def get_actual_expenses(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM actual_expenses")
        return c.fetchall()

    def update_actual_expense(self, exp_id, name, amount):
        c = self.conn.cursor()
        c.execute("UPDATE actual_expenses SET name=?, amount=? WHERE id=?", (name, amount, exp_id))
        self.conn.commit()

    def delete_actual_expense(self, exp_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM actual_expenses WHERE id=?", (exp_id,))
        self.conn.commit()

    def add_saving(self, name, amount):
        c = self.conn.cursor()
        c.execute("INSERT INTO savings (name, amount) VALUES (?, ?)", (name, amount))
        self.conn.commit()

    def get_savings(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM savings")
        return c.fetchall()

    def update_saving(self, sv_id, name, amount):
        c = self.conn.cursor()
        c.execute("UPDATE savings SET name=?, amount=? WHERE id=?", (name, amount, sv_id))
        self.conn.commit()

    def delete_saving(self, sv_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM savings WHERE id=?", (sv_id,))
        self.conn.commit()
