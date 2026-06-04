from flask import Flask, render_template, request, redirect
from cassandra.cluster import Cluster
from uuid import uuid4

app = Flask(__name__)

# Conexión a Cassandra
cluster = Cluster(['127.0.0.1'])
session = cluster.connect('catalogo')

# Crear tabla si no existe
session.execute("""
    CREATE TABLE IF NOT EXISTS vehiculos (
        id UUID PRIMARY KEY,
        marca text,
        modelo text,
        anio int,
        precio double
    )
""")

@app.route('/')
def index():
    rows = session.execute("SELECT * FROM vehiculos")
    vehiculos = []
    for row in rows:
        vehiculos.append({
            'id': row.id,  # importante para eliminar
            'marca': row.marca,
            'modelo': row.modelo,
            'anio': row.anio,
            'precio': row.precio
        })
    return render_template('catalogo.html', vehiculos=vehiculos)

@app.route('/insertar', methods=['POST'])
def insertar():
    marca = request.form['marca']
    modelo = request.form['modelo']
    anio = int(request.form['anio'])
    precio = float(request.form['precio'])

    session.execute("""
        INSERT INTO vehiculos (id, marca, modelo, anio, precio)
        VALUES (%s, %s, %s, %s, %s)
    """, (uuid4(), marca, modelo, anio, precio))

    return redirect('/')

@app.route('/buscar')
def buscar():
    q = request.args.get('q', '').lower()
    rows = session.execute("SELECT * FROM vehiculos")
    vehiculos = []
    for row in rows:
        if q in row.marca.lower() or q in row.modelo.lower():
            vehiculos.append({
                'id': row.id,
                'marca': row.marca,
                'modelo': row.modelo,
                'anio': row.anio,
                'precio': row.precio
            })
    return render_template('catalogo.html', vehiculos=vehiculos)

@app.route('/eliminar/<uuid:vehiculo_id>', methods=['POST'])
def eliminar(vehiculo_id):
    session.execute("DELETE FROM vehiculos WHERE id = %s", (vehiculo_id,))
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
