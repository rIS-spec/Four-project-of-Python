import tkinter as tk
from tkinter import messagebox
import sqlite3

# Database setup
conn = sqlite3.connect("medical_store.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS medicines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    price REAL NOT NULL
)
""")
conn.commit()

# Functions
def add_medicine():
    name = entry_name.get()
    quantity = entry_quantity.get()
    price = entry_price.get()

    if name == "" or quantity == "" or price == "":
        messagebox.showwarning("Warning", "Please fill all fields")
        return

    cursor.execute("INSERT INTO medicines (name, quantity, price) VALUES (?, ?, ?)",
                   (name, int(quantity), float(price)))
    conn.commit()
    messagebox.showinfo("Success", "Medicine added successfully")
    clear_entries()
    view_medicines()

def view_medicines():
    listbox.delete(0, tk.END)
    cursor.execute("SELECT * FROM medicines")
    for row in cursor.fetchall():
        listbox.insert(tk.END, f"ID:{row[0]} | {row[1]} | Qty:{row[2]} | Price:{row[3]}")

def delete_medicine():
    try:
        selected = listbox.get(listbox.curselection())
        med_id = selected.split('|')[0].split(':')[1].strip()
        cursor.execute("DELETE FROM medicines WHERE id=?", (med_id,))
        conn.commit()
        messagebox.showinfo("Deleted", "Medicine deleted successfully")
        view_medicines()
    except:
        messagebox.showwarning("Warning", "Please select a medicine to delete")

def clear_entries():
    entry_name.delete(0, tk.END)
    entry_quantity.delete(0, tk.END)
    entry_price.delete(0, tk.END)

# GUI Setup
root = tk.Tk()
root.title("Medical Store Management System")
root.geometry("500x500")
root.config(bg="#e6f2ff")

# Labels and Entries
tk.Label(root, text="Medicine Name:", bg="#e6f2ff").pack()
entry_name = tk.Entry(root)
entry_name.pack()

tk.Label(root, text="Quantity:", bg="#e6f2ff").pack()
entry_quantity = tk.Entry(root)
entry_quantity.pack()

tk.Label(root, text="Price (₹):", bg="#e6f2ff").pack()
entry_price = tk.Entry(root)
entry_price.pack()

# Buttons
tk.Button(root, text="Add Medicine", command=add_medicine, bg="#007acc", fg="white").pack(pady=5)
tk.Button(root, text="View All", command=view_medicines, bg="#00b33c", fg="white").pack(pady=5)
tk.Button(root, text="Delete Selected", command=delete_medicine, bg="#e62e00", fg="white").pack(pady=5)
tk.Button(root, text="Clear Fields", command=clear_entries, bg="#808080", fg="white").pack(pady=5)
tk.Button(root, text="Exit", command=root.destroy, bg="#ff6600", fg="white").pack(pady=5)

# Listbox to display data
listbox = tk.Listbox(root, width=60)
listbox.pack(pady=10)

view_medicines()
root.mainloop()
