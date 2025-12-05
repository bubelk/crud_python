import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector

def get_conn():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="katalog"
    )

def load_data():
    for item in tree.get_children():
        tree.delete(item)

    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Filmy")
    for row in cursor.fetchall():
        tree.insert("", tk.END, values=row)

    conn.close()


def add_movie():
    t, r, rok, oc = entry_tytul.get(), entry_rezyser.get(), entry_rok.get(), entry_ocena.get()

    if not t or not r or not rok or not oc:
        messagebox.showwarning("Uwaga", "Uzupełnij wszystkie pola!")
        return

    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO Filmy (tytul, rezyser, rok, ocena) VALUES (%s, %s, %s, %s)",
        (t, r, rok, oc)
    )
    conn.commit()
    conn.close()

    load_data()
    clear_form()

def delete_movie():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Uwaga", "Nic nie wybrano!")
        return

    movie_id = tree.item(selected)["values"][0]

    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Filmy WHERE id = %s", (movie_id,))
    conn.commit()
    conn.close()

    load_data()
    clear_form()


def search_movie():
    phrase = entry_search.get()

    for item in tree.get_children():
        tree.delete(item)

    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Filmy WHERE tytul LIKE %s", (f"%{phrase}%",))
    for row in cursor.fetchall():
        tree.insert("", tk.END, values=row)

    conn.close()


def on_row_select(event):
    selected = tree.selection()
    if not selected:
        return

    row = tree.item(selected)["values"]
    entry_tytul.delete(0, tk.END)
    entry_rezyser.delete(0, tk.END)
    entry_rok.delete(0, tk.END)
    entry_ocena.delete(0, tk.END)

    entry_tytul.insert(0, row[1])
    entry_rezyser.insert(0, row[2])
    entry_rok.insert(0, row[3])
    entry_ocena.insert(0, row[4])


def update_movie():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Uwaga", "Wybierz rekord do aktualizacji!")
        return

    movie_id = tree.item(selected)["values"][0]

    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE Filmy SET tytul=%s, rezyser=%s, rok=%s, ocena=%s WHERE id=%s",
        (entry_tytul.get(), entry_rezyser.get(), entry_rok.get(), entry_ocena.get(), movie_id)
    )
    conn.commit()
    conn.close()

    load_data()
    clear_form()


def clear_form():
    entry_tytul.delete(0, tk.END)
    entry_rezyser.delete(0, tk.END)
    entry_rok.delete(0, tk.END)
    entry_ocena.delete(0, tk.END)

root = tk.Tk()
root.title("Prosty Katalog Filmów (CRUD)")
root.geometry("1000x400")

tk.Label(root, text="Tytuł").grid(row=0, column=0)
entry_tytul = tk.Entry(root)
entry_tytul.grid(row=0, column=1)

tk.Label(root, text="Reżyser").grid(row=1, column=0)
entry_rezyser = tk.Entry(root)
entry_rezyser.grid(row=1, column=1)

tk.Label(root, text="Rok").grid(row=2, column=0)
entry_rok = tk.Entry(root)
entry_rok.grid(row=2, column=1)

tk.Label(root, text="Ocena").grid(row=3, column=0)
entry_ocena = tk.Entry(root)
entry_ocena.grid(row=3, column=1)

tk.Button(root, text="Dodaj", command=add_movie).grid(row=4, column=0, pady=10)
tk.Button(root, text="Aktualizuj", command=update_movie).grid(row=4, column=1)
tk.Button(root, text="Usuń", command=delete_movie).grid(row=4, column=2)

tk.Label(root, text="Szukaj tytułu:").grid(row=5, column=0)
entry_search = tk.Entry(root)
entry_search.grid(row=5, column=1)
tk.Button(root, text="Szukaj", command=search_movie).grid(row=5, column=2)

columns = ("id", "tytul", "rezyser", "rok", "ocena")
tree = ttk.Treeview(root, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
tree.grid(row=6, column=0, columnspan=4, pady=10)

tree.bind("<<TreeviewSelect>>", on_row_select)

load_data()

root.mainloop()
