import tkinter as tk
from tkinter import messagebox
import sqlite3

# ---------- DATABASE ----------
def connect_db():
    conn = sqlite3.connect("office.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            department TEXT,
            position TEXT,
            contact TEXT
        )
    """)
    conn.commit()
    conn.close()

def insert_employee(name, dept, pos, contact):
    conn = sqlite3.connect("office.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO employees (name, department, position, contact) VALUES (?, ?, ?, ?)",
                   (name, dept, pos, contact))
    conn.commit()
    conn.close()

def view_employees():
    conn = sqlite3.connect("office.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees")
    rows = cursor.fetchall()
    conn.close()
    return rows

def delete_employee(emp_id):
    conn = sqlite3.connect("office.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM employees WHERE id=?", (emp_id,))
    conn.commit()
    conn.close()

def update_employee(emp_id, name, dept, pos, contact):
    conn = sqlite3.connect("office.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE employees SET name=?, department=?, position=?, contact=? WHERE id=?",
                   (name, dept, pos, contact, emp_id))
    conn.commit()
    conn.close()

# ---------- GUI ----------
def refresh_list():
    listbox.delete(0, tk.END)
    for row in view_employees():
        listbox.insert(tk.END, f"{row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]}")

def add_employee():
    name = name_entry.get()
    dept = dept_entry.get()
    pos = pos_entry.get()
    contact = contact_entry.get()
    if name == "" or dept == "":
        messagebox.showwarning("Warning", "Name and Department are required!")
    else:
        insert_employee(name, dept, pos, contact)
        refresh_list()
        clear_fields()

def delete_selected():
    try:
        selected = listbox.get(listbox.curselection())
        emp_id = selected.split('|')[0].strip()
        delete_employee(emp_id)
        refresh_list()
    except:
        messagebox.showwarning("Warning", "Please select an employee to delete!")

def update_selected():
    try:
        selected = listbox.get(listbox.curselection())
        emp_id = selected.split('|')[0].strip()
        update_employee(emp_id, name_entry.get(), dept_entry.get(), pos_entry.get(), contact_entry.get())
        refresh_list()
        clear_fields()
    except:
        messagebox.showwarning("Warning", "Please select an employee to update!")

def fill_fields(event):
    try:
        selected = listbox.get(listbox.curselection())
        parts = [p.strip() for p in selected.split('|')]
        name_entry.delete(0, tk.END); name_entry.insert(tk.END, parts[1])
        dept_entry.delete(0, tk.END); dept_entry.insert(tk.END, parts[2])
        pos_entry.delete(0, tk.END); pos_entry.insert(tk.END, parts[3])
        contact_entry.delete(0, tk.END); contact_entry.insert(tk.END, parts[4])
    except:
        pass

def clear_fields():
    name_entry.delete(0, tk.END)
    dept_entry.delete(0, tk.END)
    pos_entry.delete(0, tk.END)
    contact_entry.delete(0, tk.END)

# ---------- MAIN WINDOW ----------
connect_db()
root = tk.Tk()
root.title("Basic Office Management System")
root.geometry("600x400")
root.config(bg="#F0F0F0")

# Labels and Entry boxes
tk.Label(root, text="Employee Name").grid(row=0, column=0, padx=10, pady=5)
tk.Label(root, text="Department").grid(row=1, column=0, padx=10, pady=5)
tk.Label(root, text="Position").grid(row=2, column=0, padx=10, pady=5)
tk.Label(root, text="Contact").grid(row=3, column=0, padx=10, pady=5)

name_entry = tk.Entry(root); name_entry.grid(row=0, column=1, padx=10, pady=5)
dept_entry = tk.Entry(root); dept_entry.grid(row=1, column=1, padx=10, pady=5)
pos_entry = tk.Entry(root); pos_entry.grid(row=2, column=1, padx=10, pady=5)
contact_entry = tk.Entry(root); contact_entry.grid(row=3, column=1, padx=10, pady=5)

# Buttons
tk.Button(root, text="Add", width=10, command=add_employee).grid(row=0, column=2, padx=10)
tk.Button(root, text="Update", width=10, command=update_selected).grid(row=1, column=2)
tk.Button(root, text="Delete", width=10, command=delete_selected).grid(row=2, column=2)
tk.Button(root, text="Clear", width=10, command=clear_fields).grid(row=3, column=2)

# Listbox
listbox = tk.Listbox(root, width=70, height=10)
listbox.grid(row=5, column=0, columnspan=3, padx=10, pady=10)
listbox.bind('<<ListboxSelect>>', fill_fields)

# Load data
refresh_list()

root.mainloop()
