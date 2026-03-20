import tkinter as tk
from tkinter import messagebox, simpledialog
import sqlite3

conn = sqlite3.connect("students.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT,
    last_name TEXT,
    middle_name TEXT,
    group_name TEXT,
    grade1 REAL,
    grade2 REAL,
    grade3 REAL,
    grade4 REAL
)
""")
conn.commit()

class Student:
    def __init__(self, first_name, last_name, middle_name, group_name, grades):
        self.first_name = first_name
        self.last_name = last_name
        self.middle_name = middle_name
        self.group_name = group_name
        self.grades = grades

def add_student():
    fn = simpledialog.askstring("Имя", "Введите имя:")
    ln = simpledialog.askstring("Фамилия", "Введите фамилию:")
    mn = simpledialog.askstring("Отчество", "Введите отчество:")
    group = simpledialog.askstring("Группа", "Введите группу:")
    grades = []
    for i in range(4):
        g = simpledialog.askfloat("Оценка", f"Введите оценку {i+1}:")
        grades.append(g)
    cursor.execute("INSERT INTO students (first_name,last_name,middle_name,group_name,grade1,grade2,grade3,grade4) VALUES (?,?,?,?,?,?,?,?)",
                   (fn, ln, mn, group, grades[0], grades[1], grades[2], grades[3]))
    conn.commit()
    messagebox.showinfo("Успех", "Студент добавлен")

def view_all_students():
    cursor.execute("SELECT id, first_name, last_name, middle_name, group_name FROM students")
    students = cursor.fetchall()
    text = ""
    for s in students:
        text += f"ID:{s[0]} {s[1]} {s[2]} {s[3]}, Группа: {s[4]}\n"
    messagebox.showinfo("Все студенты", text if text else "Нет студентов")

def view_student():
    sid = simpledialog.askinteger("ID", "Введите ID студента:")
    cursor.execute("SELECT * FROM students WHERE id=?", (sid,))
    s = cursor.fetchone()
    if not s:
        messagebox.showerror("Ошибка", "Студент не найден")
        return
    grades = s[5:9]
    avg = sum(grades)/4
    info = f"{s[1]} {s[2]} {s[3]}, Группа: {s[4]}\nОценки: {grades}\nСредний балл: {avg:.2f}"
    messagebox.showinfo("Информация о студенте", info)

def edit_student():
    sid = simpledialog.askinteger("ID", "Введите ID студента для редактирования:")
    cursor.execute("SELECT * FROM students WHERE id=?", (sid,))
    s = cursor.fetchone()
    if not s:
        messagebox.showerror("Ошибка", "Студент не найден")
        return
    fn = simpledialog.askstring("Имя", "Введите имя:", initialvalue=s[1])
    ln = simpledialog.askstring("Фамилия", "Введите фамилию:", initialvalue=s[2])
    mn = simpledialog.askstring("Отчество", "Введите отчество:", initialvalue=s[3])
    group = simpledialog.askstring("Группа", "Введите группу:", initialvalue=s[4])
    grades = []
    for i in range(4):
        g = simpledialog.askfloat("Оценка", f"Введите оценку {i+1}:", initialvalue=s[5+i])
        grades.append(g)
    cursor.execute("UPDATE students SET first_name=?, last_name=?, middle_name=?, group_name=?, grade1=?, grade2=?, grade3=?, grade4=? WHERE id=?",
                   (fn, ln, mn, group, grades[0], grades[1], grades[2], grades[3], sid))
    conn.commit()
    messagebox.showinfo("Успех", "Студент обновлен")

def delete_student():
    sid = simpledialog.askinteger("ID", "Введите ID студента для удаления:")
    cursor.execute("SELECT * FROM students WHERE id=?", (sid,))
    if not cursor.fetchone():
        messagebox.showerror("Ошибка", "Студент не найден")
        return
    cursor.execute("DELETE FROM students WHERE id=?", (sid,))
    conn.commit()
    messagebox.showinfo("Успех", "Студент удален")

def avg_group():
    group = simpledialog.askstring("Группа", "Введите название группы:")
    cursor.execute("SELECT grade1, grade2, grade3, grade4 FROM students WHERE group_name=?", (group,))
    grades_list = cursor.fetchall()
    if not grades_list:
        messagebox.showinfo("Средний балл", "Студентов в этой группе нет")
        return
    total = sum(sum(g) for g in grades_list)
    count = len(grades_list)*4
    messagebox.showinfo("Средний балл", f"Средний балл группы {group}: {total/count:.2f}")

root = tk.Tk()
root.title("Управление студентами")
root.geometry("300x350")

tk.Button(root, text="Добавить студента", width=25, command=add_student).pack(pady=5)
tk.Button(root, text="Просмотреть всех студентов", width=25, command=view_all_students).pack(pady=5)
tk.Button(root, text="Просмотреть студента", width=25, command=view_student).pack(pady=5)
tk.Button(root, text="Редактировать студента", width=25, command=edit_student).pack(pady=5)
tk.Button(root, text="Удалить студента", width=25, command=delete_student).pack(pady=5)
tk.Button(root, text="Средний балл группы", width=25, command=avg_group).pack(pady=5)

root.mainloop()
conn.close()