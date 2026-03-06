from database import crear_base
from flask import Flask, render_template, request, redirect, url_for, session
import psycopg2
import pandas as pd
from flask import send_file
import os
from flask import request



app = Flask(__name__)

app.secret_key = "clave_super_secreta"
DATABASE_URL = "postgresql://postgres.mbakezjvfnotfnvnhijz:Lorenzo%241106%24%24@aws-1-us-east-1.pooler.supabase.com:6543/postgres"

def get_connection():
    return psycopg2.connect(DATABASE_URL)
    
# Diccionario de usuarios
usuarios = {
    "Thiago Silva": "1",
    "Cleiton Silva": "1",
    "Ivan Perez": "1"
}

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form["usuario"]
        password = request.form["password"]

        # Verificar que el usuario esté en el diccionario y que la contraseña coincida
        if usuario in usuarios and usuarios[usuario] == password:
            session["usuario"] = usuario
            return redirect(url_for("dashboard"))
        else:
            # Si las credenciales son incorrectas, muestra el popup
            return render_template("login.html", error="Incorrect username or password")

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "usuario" in session:
        return render_template("dashboard.html", usuario=session["usuario"])
    return redirect(url_for("login"))

 
@app.route("/logout")
def logout():
    session.pop("usuario", None)
    return redirect(url_for("login"))

@app.route("/equipos", methods=["GET", "POST"])
def equipos():
    if "usuario" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        # Obtener los datos del formulario
        sensor = request.form["sensor"]
        controller = request.form["controller"]
        customer = request.form["customer"]
        line = request.form["line"]
        station = request.form["station"]
        generation = request.form["generation"]
        standoff = request.form["standoff"]

        
        # Conexión a la base de datos para verificar si ya existe un equipo con ese nombre
        try:
            conn = get_connection()
            cursor = conn.cursor()

            # Verificamos si ya existe un equipo con el mismo nombre
            cursor.execute("SELECT * FROM public.equipos WHERE sensor = %s", (sensor,))
            existing_team = cursor.fetchone()

            if existing_team:
                # Si ya existe, mostrar mensaje de error
                return render_template("insertar_equipo.html", error="Ya existe un equipo con ese sensor.")

            # Si no existe, insertamos el nuevo equipo
            cursor.execute("""
            INSERT INTO equipos (sensor, controller, customer, line, station, generation, standoff)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (sensor, controller, customer, line, station, generation, standoff))

            conn.commit()
            conn.close()

            # Redirigir después de insertar el equipo
            return redirect(url_for("equipos", success="Equipo guardado correctamente."))

        except psycopg2.error as e:
            # Manejo de errores de la base de datos
            return render_template("insertar_equipo.html", error=f"Error al guardar el equipo: {e}")

    # Si la solicitud es GET, muestra el formulario
    return render_template("insertar_equipo.html")

    
@app.route("/ver_equipos", methods=["GET"])

def ver_equipos():
    
    
    if "usuario" not in session:
        return redirect(url_for("login"))

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM public.equipos")
    datos = cursor.fetchall()
    conn.close()

    return render_template("ver_equipos.html", equipos=datos)
    
    buscar = request.args.get("buscar", "")
    
    conn = get_connection()
    cursor = conn.cursor()
    
    if buscar != "":
        consulta = "SELECT * FROM public.equipos WHERE Sensor ILIKE %s"
        cursor.execute(consulta, ("%" + buscar + "%",))
    else:
        cursor.execute("SELECT * FROM public.equipos")
        equipos = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return render_template("equipos.html",equipos=equipos, buscar=buscar)
        print("buscar:", buscar)
        
    
@app.route("/eliminar/<int:id>")
def eliminar(id):
    if "usuario" not in session:
        return redirect(url_for("login"))

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM public.equipos WHERE id = %s", (id,))
    conn.commit()
    conn.close()

    return redirect(url_for("ver_equipos"))
    
@app.route("/Editar/<int:id>", methods=["GET", "POST"])
def Editar(id):
    if "usuario" not in session:
        return redirect(url_for("login"))

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":
        sensor = request.form["sensor"]
        controller = request.form["controller"]
        customer = request.form["customer"]
        line = request.form["line"]
        station = request.form["station"]
        generation = request.form["generation"]
        standoff = request.form["standoff"]

        cursor.execute("""
        UPDATE equipos
        SET sensor = %s, controller = %s, customer = %s, line = %s, station = %s, generation = %s, standoff = %s
        WHERE id = %s
        """, (sensor, controller, customer, line, station, generation, standoff, id))

        conn.commit()
        conn.close()
        return redirect(url_for("ver_equipos"))

    cursor.execute("SELECT * FROM public.equipos WHERE id = %s", (id,))
    equipo = cursor.fetchone()
    conn.close()

    return render_template("Editar_equipo.html", equipo=equipo)
    
@app.route("/exportar_excel")
def exportar_excel():
    
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT sensor, controller, customer, line, station, generation, standoff FROM equipos")
    datos = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    df = pd.DataFrame(datos, columns=["sensor", "controller", "customer", "line", "station", "generation", "standoff"])
    
    archivo = "Sensor_Mexico.xlsx"
    df.to_excel(archivo, index=False)
    return send_file(archivo, as_attachment=True)

 
if __name__ == "__main__":
    import webbrowser
    import threading
    
    url = "http://127.0.0.1:5000"
    threading.Timer(1, lambda: webbrowser.open(url)).start()
    app.run(debug=False)