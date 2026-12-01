import sqlite3 as sql
import os

# aqui se prepara la carpeta donde se va aguardar la DB, si no existe se crea una.
# carpeta = "aqui va la ruta donde quieren que se aguarde la DB"
carpeta = "D:/Tareas_hash/database"
if not os.path.exists(carpeta):
    os.makedirs(carpeta)

ruta_db = os.path.join(carpeta, "tareas.db")

# Se crea la DB con esta función.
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

# Con está función se aguardan los hash de los documentos(tareas).
def tarea_save(cursor, alumno, archivo, hash_valor, fecha):
    cursor.execute("""
        INSERT INTO tareas (alumno, nombre_archivo, hash, fecha)
        VALUES (?, ?, ?, ?)
    """, (alumno, archivo, str(hash_valor.value), fecha))
    
    return cursor.lastrowid