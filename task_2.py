import tkinter as tk
from tkinter import simpledialog, messagebox
import sqlite3

conn = sqlite3.connect("resource/drinks.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS alcohol (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    strength REAL,
    stock REAL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS cocktail (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    price REAL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS cocktail_ingredient (
    cocktail_id INTEGER,
    alcohol_id INTEGER,
    amount REAL,
    FOREIGN KEY(cocktail_id) REFERENCES cocktail(id),
    FOREIGN KEY(alcohol_id) REFERENCES alcohol(id)
)
""")
conn.commit()

def add_alcohol():
    name = simpledialog.askstring("Название", "Введите название напитка:")
    strength = simpledialog.askfloat("Крепость", "Введите крепость (в %):")
    stock = simpledialog.askfloat("Запас", "Введите количество на складе (л):")
    cursor.execute("INSERT INTO alcohol (name,strength,stock) VALUES (?,?,?)", (name,strength,stock))
    conn.commit()
    messagebox.showinfo("Успех", "Алкоголь добавлен")

def view_alcohol():
    cursor.execute("SELECT id,name,strength,stock FROM alcohol")
    drinks = cursor.fetchall()
    text = ""
    for d in drinks:
        text += f"ID:{d[0]} {d[1]} {d[2]}% Остаток: {d[3]}л\n"
    messagebox.showinfo("Алкоголь", text if text else "Нет данных")

def add_cocktail():
    name = simpledialog.askstring("Название", "Введите название коктейля:")
    price = simpledialog.askfloat("Цена", "Введите цену коктейля:")
    cursor.execute("INSERT INTO cocktail (name,price) VALUES (?,?)", (name,price))
    cocktail_id = cursor.lastrowid
    while True:
        cursor.execute("SELECT id,name,stock FROM alcohol")
        drinks = cursor.fetchall()
        if not drinks:
            messagebox.showwarning("Ошибка", "Нет алкоголя для добавления в коктейль")
            break
        options = "\n".join([f"{d[0]}:{d[1]} Остаток:{d[2]}л" for d in drinks])
        aid = simpledialog.askinteger("Ингредиент", f"Выберите ID напитка для коктейля или 0 для окончания:\n{options}")
        if aid == 0 or aid is None:
            break
        amount = simpledialog.askfloat("Количество", "Введите количество (л):")
        cursor.execute("INSERT INTO cocktail_ingredient (cocktail_id, alcohol_id, amount) VALUES (?,?,?)", (cocktail_id,aid,amount))
    conn.commit()
    messagebox.showinfo("Успех", "Коктейль добавлен")

def view_cocktails():
    cursor.execute("SELECT id,name,price FROM cocktail")
    cocktails = cursor.fetchall()
    text = ""
    for c in cocktails:
        cursor.execute("SELECT alcohol.name, cocktail_ingredient.amount, alcohol.strength FROM cocktail_ingredient JOIN alcohol ON cocktail_ingredient.alcohol_id=alcohol.id WHERE cocktail_id=?", (c[0],))
        ingredients = cursor.fetchall()
        if ingredients:
            strength = sum(i[1]*i[2] for i in ingredients)/sum(i[1] for i in ingredients)
            ing_text = ", ".join([f"{i[0]}:{i[1]}л" for i in ingredients])
            text += f"{c[1]} Цена: {c[2]} Крепость: {strength:.1f}% Состав: {ing_text}\n"
        else:
            text += f"{c[1]} Цена: {c[2]} Состав отсутствует\n"
    messagebox.showinfo("Коктейли", text if text else "Нет коктейлей")

def sell_drink():
    cursor.execute("SELECT id,name FROM alcohol")
    drinks = cursor.fetchall()
    options = "\n".join([f"{d[0]}:{d[1]}" for d in drinks])
    choice = simpledialog.askinteger("Продажа алкоголя", f"Выберите ID напитка для продажи:\n{options}")
    amount = simpledialog.askfloat("Количество", "Введите количество (л):")
    cursor.execute("UPDATE alcohol SET stock = stock - ? WHERE id=?", (amount,choice))
    conn.commit()
    messagebox.showinfo("Продажа", "Продано")

def sell_cocktail():
    cursor.execute("SELECT id,name FROM cocktail")
    cocktails = cursor.fetchall()
    options = "\n".join([f"{c[0]}:{c[1]}" for c in cocktails])
    choice = simpledialog.askinteger("Продажа коктейля", f"Выберите ID коктейля для продажи:\n{options}")
    cursor.execute("SELECT alcohol_id, amount FROM cocktail_ingredient WHERE cocktail_id=?", (choice,))
    ingredients = cursor.fetchall()
    for i in ingredients:
        cursor.execute("UPDATE alcohol SET stock=stock-? WHERE id=?", (i[1],i[0]))
    conn.commit()
    messagebox.showinfo("Продажа", "Коктейль продан")

def replenish_stock():
    cursor.execute("SELECT id,name,stock FROM alcohol")
    drinks = cursor.fetchall()
    options = "\n".join([f"{d[0]}:{d[1]} Остаток:{d[2]}л" for d in drinks])
    choice = simpledialog.askinteger("Пополнение", f"Выберите ID напитка для пополнения:\n{options}")
    amount = simpledialog.askfloat("Количество", "Введите количество (л):")
    cursor.execute("UPDATE alcohol SET stock=stock+? WHERE id=?", (amount,choice))
    conn.commit()
    messagebox.showinfo("Пополнение", "Запасы обновлены")

root = tk.Tk()
root.title("I love drink")
root.geometry("350x400")

tk.Button(root, text="Добавить алкоголь", width=30, command=add_alcohol).pack(pady=5)
tk.Button(root, text="Просмотр алкоголя", width=30, command=view_alcohol).pack(pady=5)
tk.Button(root, text="Добавить коктейль", width=30, command=add_cocktail).pack(pady=5)
tk.Button(root, text="Просмотр коктейлей", width=30, command=view_cocktails).pack(pady=5)
tk.Button(root, text="Продать алкоголь", width=30, command=sell_drink).pack(pady=5)
tk.Button(root, text="Продать коктейль", width=30, command=sell_cocktail).pack(pady=5)
tk.Button(root, text="Пополнить запасы", width=30, command=replenish_stock).pack(pady=5)

root.mainloop()
conn.close()