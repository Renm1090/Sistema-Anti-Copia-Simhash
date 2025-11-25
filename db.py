import sqlite3 as sql
import os

carpeta = "D:/Tareas_hash/database"
if not os.path.exists(carpeta):
    os.makedirs(carpeta)

ruta_db = os.path.join(carpeta, "tareas.db")


def create_bd():
    con = sql.connect(ruta_db)
    cur = con.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS tareas(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        alumno TEXT NOT NULL,
        nombre_archivo TEXT NOT NULL,
        hash TEXT NOT NULL,
        fecha TEXT NOT NULL
    )
    """)

    con.commit()
    return con, cur


def tarea_save(cursor, alumno, archivo, hash_valor, fecha):
    cursor.execute("""
        INSERT INTO tareas (alumno, nombre_archivo, hash, fecha)
        VALUES (?, ?, ?, ?)
    """, (alumno, archivo, str(hash_valor.value), fecha))
    
    return cursor.lastrowid