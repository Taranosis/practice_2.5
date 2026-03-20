import tkinter as tk
from tkinter import simpledialog, messagebox
import requests
import sqlite3

API_URL = "https://www.cbr-xml-daily.ru/daily_json.js"

conn = sqlite3.connect("currency.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS group_currency (
    group_id INTEGER,
    code TEXT,
    FOREIGN KEY(group_id) REFERENCES groups(id)
)
""")
conn.commit()

def get_rates():
    try:
        r = requests.get(API_URL, timeout=5)
        r.raise_for_status()
        return r.json().get("Valute", {})
    except requests.RequestException as e:
        messagebox.showerror("Ошибка", f"Не удалось получить курсы: {e}")
        return {}

class CurrencyMonitorDB(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Монитор валют")
        self.geometry("600x400")
        self.rates = {}

        self.text = tk.Text(self, wrap="word")
        self.text.pack(expand=True, fill="both")

        btn_frame = tk.Frame(self)
        btn_frame.pack(fill="x")

        tk.Button(btn_frame, text="Все курсы", command=self.show_all).pack(side="left")
        tk.Button(btn_frame, text="Курс по коду", command=self.show_one).pack(side="left")
        tk.Button(btn_frame, text="Создать группу", command=self.create_group).pack(side="left")
        tk.Button(btn_frame, text="Список групп", command=self.list_groups).pack(side="left")
        tk.Button(btn_frame, text="Добавить валюту в группу", command=self.add_to_group).pack(side="left")
        tk.Button(btn_frame, text="Удалить валюту из группы", command=self.remove_from_group).pack(side="left")
        tk.Button(btn_frame, text="Обновить курсы", command=self.update_rates).pack(side="left")

        self.update_rates()

    def update_rates(self):
        self.rates = get_rates()
        self.text.insert("end", "Курсы обновлены\n")
        self.text.see("end")

    def show_all(self):
        self.text.delete("1.0", "end")
        for code, val in self.rates.items():
            self.text.insert("end", f"{code}: {val['Value']}\n")

    def show_one(self):
        code = simpledialog.askstring("Курс валюты", "Введите код валюты").upper()
        value = self.rates.get(code, {}).get('Value')
        self.text.delete("1.0", "end")
        if value is not None:
            self.text.insert("end", f"{code}: {value}\n")
        else:
            self.text.insert("end", "Валюта не найдена\n")

    def create_group(self):
        name = simpledialog.askstring("Создать группу", "Имя группы").strip()
        if not name:
            return
        try:
            cursor.execute("INSERT INTO groups (name) VALUES (?)", (name,))
            conn.commit()
        except:
            messagebox.showinfo("Инфо", "Группа уже существует")
            return
        group_id = cursor.lastrowid
        while True:
            code = simpledialog.askstring("Добавить валюту", "Код валюты (Enter — выход)").upper()
            if not code:
                break
            if code in self.rates:
                cursor.execute("INSERT INTO group_currency (group_id, code) VALUES (?,?)", (group_id, code))
            else:
                messagebox.showwarning("Ошибка", "Валюта не найдена")
        conn.commit()
        messagebox.showinfo("Сохранено", "Группа сохранена")

    def list_groups(self):
        self.text.delete("1.0", "end")
        cursor.execute("SELECT id,name FROM groups")
        groups = cursor.fetchall()
        if not groups:
            self.text.insert("end", "Нет групп\n")
        else:
            for g in groups:
                cursor.execute("SELECT code FROM group_currency WHERE group_id=?", (g[0],))
                codes = [c[0] for c in cursor.fetchall()]
                self.text.insert("end", f"{g[1]}: {codes}\n")

    def add_to_group(self):
        cursor.execute("SELECT id,name FROM groups")
        groups = cursor.fetchall()
        if not groups:
            messagebox.showerror("Ошибка", "Нет групп")
            return
        options = "\n".join([f"{g[0]}:{g[1]}" for g in groups])
        gid = simpledialog.askinteger("Группа", f"Выберите ID группы:\n{options}")
        code = simpledialog.askstring("Валюта", "Введите код валюты").upper()
        if code not in self.rates:
            messagebox.showerror("Ошибка", "Валюта не найдена")
            return
        cursor.execute("SELECT 1 FROM group_currency WHERE group_id=? AND code=?", (gid, code))
        if cursor.fetchone():
            messagebox.showinfo("Инфо", "Валюта уже в группе")
            return
        cursor.execute("INSERT INTO group_currency (group_id, code) VALUES (?,?)", (gid, code))
        conn.commit()
        messagebox.showinfo("Добавлено", "Валюта добавлена в группу")

    def remove_from_group(self):
        cursor.execute("SELECT id,name FROM groups")
        groups = cursor.fetchall()
        if not groups:
            messagebox.showerror("Ошибка", "Нет групп")
            return
        options = "\n".join([f"{g[0]}:{g[1]}" for g in groups])
        gid = simpledialog.askinteger("Группа", f"Выберите ID группы:\n{options}")
        code = simpledialog.askstring("Валюта", "Введите код валюты").upper()
        cursor.execute("SELECT 1 FROM group_currency WHERE group_id=? AND code=?", (gid, code))
        if not cursor.fetchone():
            messagebox.showerror("Ошибка", "Валюта не найдена в группе")
            return
        cursor.execute("DELETE FROM group_currency WHERE group_id=? AND code=?", (gid, code))
        conn.commit()
        messagebox.showinfo("Удалено", "Валюта удалена из группы")

if __name__ == "__main__":
    app = CurrencyMonitorDB()
    app.mainloop()
    conn.close()