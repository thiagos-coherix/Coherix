import sqlite3

def crear_base():
    conn = sqlite3.connect("sistema.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS equipos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sensor TEXT NOT NULL,
        controller TEXT NOT NULL,
        customer TEXT NOT NULL,
        line TEXT NOT NULL,
        station TEXT NOT NULL,
        generation TEXT NOT NULL,
        standoff TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()