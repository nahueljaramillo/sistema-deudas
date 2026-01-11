import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

# ------------------ BASE DE DATOS ------------------

conn = sqlite3.connect("deudas.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS clientes (
    id_cliente INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS deudas (
    id_deuda INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente INTEGER,
    descripcion TEXT,
    monto_total REAL,
    saldo REAL,
    FOREIGN KEY(id_cliente) REFERENCES clientes(id_cliente)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS pagos (
    id_pago INTEGER PRIMARY KEY AUTOINCREMENT,
    id_deuda INTEGER,
    fecha TEXT,
    monto REAL,
    FOREIGN KEY(id_deuda) REFERENCES deudas(id_deuda)
)
""")

conn.commit()

# ------------------ FUNCIONES ------------------

def cargar_clientes():
    clientes_combo["values"] = []
    cursor.execute("""
        SELECT DISTINCT c.id_cliente, c.nombre
        FROM clientes c
        JOIN deudas d ON c.id_cliente = d.id_cliente
        WHERE d.saldo > 0
    """)
    datos = cursor.fetchall()
    clientes_combo["values"] = [f"{c[0]} - {c[1]}" for c in datos]

def cargar_deudas(event=None):
    deudas_combo.set("")
    deudas_combo["values"] = []
    if not clientes_combo.get():
        return

    id_cliente = clientes_combo.get().split(" - ")[0]
    cursor.execute("""
        SELECT id_deuda, descripcion, saldo
        FROM deudas
        WHERE id_cliente = ? AND saldo > 0
    """, (id_cliente,))
    datos = cursor.fetchall()
    deudas_combo["values"] = [f"{d[0]} - {d[1]} ($ {d[2]})" for d in datos]

def agregar_cliente():
    nombre = entry_cliente.get()
    if not nombre:
        return
    cursor.execute("INSERT INTO clientes (nombre) VALUES (?)", (nombre,))
    conn.commit()
    entry_cliente.delete(0, tk.END)
    cargar_clientes()
    messagebox.showinfo("OK", "Cliente agregado")

def agregar_deuda():
    if not clientes_combo.get():
        return
    id_cliente = clientes_combo.get().split(" - ")[0]
    descripcion = entry_desc.get()
    monto = entry_monto.get()

    if not descripcion or not monto:
        return

    cursor.execute("""
        INSERT INTO deudas (id_cliente, descripcion, monto_total, saldo)
        VALUES (?, ?, ?, ?)
    """, (id_cliente, descripcion, float(monto), float(monto)))
    conn.commit()

    entry_desc.delete(0, tk.END)
    entry_monto.delete(0, tk.END)
    cargar_deudas()
    messagebox.showinfo("OK", "Deuda registrada")

def registrar_pago():
    if not deudas_combo.get():
        return

    id_deuda = deudas_combo.get().split(" - ")[0]
    monto = float(entry_pago.get())

    cursor.execute("SELECT saldo FROM deudas WHERE id_deuda = ?", (id_deuda,))
    saldo = cursor.fetchone()[0]

    if monto > saldo:
        messagebox.showerror("Error", "El pago supera el saldo")
        return

    nuevo_saldo = saldo - monto

    cursor.execute("UPDATE deudas SET saldo = ? WHERE id_deuda = ?", (nuevo_saldo, id_deuda))
    cursor.execute("""
        INSERT INTO pagos (id_deuda, fecha, monto)
        VALUES (?, ?, ?)
    """, (id_deuda, datetime.now().strftime("%Y-%m-%d %H:%M"), monto))

    conn.commit()
    entry_pago.delete(0, tk.END)

    cargar_deudas()
    cargar_clientes()

    messagebox.showinfo("Pago registrado", "Pago aplicado correctamente")

# ------------------ INTERFAZ ------------------

root = tk.Tk()
root.title("Sistema de Gestión de Deudas")
root.geometry("600x500")

frame = tk.Frame(root)
frame.pack(padx=10, pady=10, fill="both", expand=True)

# CLIENTE
tk.Label(frame, text="Nuevo Cliente").pack()
entry_cliente = tk.Entry(frame)
entry_cliente.pack()
tk.Button(frame, text="Agregar Cliente", command=agregar_cliente).pack(pady=5)

# LISTA CLIENTES
tk.Label(frame, text="Clientes con Deudas").pack(pady=10)
clientes_combo = ttk.Combobox(frame, state="readonly")
clientes_combo.pack()
clientes_combo.bind("<<ComboboxSelected>>", cargar_deudas)

# DEUDA
tk.Label(frame, text="Nueva Deuda").pack(pady=10)
entry_desc = tk.Entry(frame)
entry_desc.pack()
entry_desc.insert(0, "Descripción")

entry_monto = tk.Entry(frame)
entry_monto.pack()
entry_monto.insert(0, "Monto")

tk.Button(frame, text="Agregar Deuda", command=agregar_deuda).pack(pady=5)

# LISTA DEUDAS
tk.Label(frame, text="Deudas Pendientes").pack(pady=10)
deudas_combo = ttk.Combobox(frame, state="readonly", width=50)
deudas_combo.pack()

# PAGO
tk.Label(frame, text="Registrar Pago").pack(pady=10)
entry_pago = tk.Entry(frame)
entry_pago.pack()
tk.Button(frame, text="Pagar", command=registrar_pago).pack(pady=5)

cargar_clientes()

root.mainloop()
