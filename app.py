print("ESTOY EN APP CORRECTO")
from flask_sqlalchemy import SQLAlchemy
from flask import Flask, render_template, request, redirect, url_for
from bpInventario import bp_inventario
import pymysql

app = Flask(__name__)
app.register_blueprint(bp_inventario)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/eventify_hn'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
class Proveedor(db.Model):
    __tablename__ = 'proveedores'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100))
    telefono = db.Column(db.String(20))
    
def get_connection():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='',
        database='eventify_hn',
        cursorclass=pymysql.cursors.DictCursor
    )


# ------------------ HOME ------------------
@app.route('/')
def home():
    return render_template('index.html')


@app.route('/admin')
def admin():
    return render_template('admin.html')


# ------------------ RESERVAS (CATÁLOGO) ------------------
@app.route('/reservas')
def vista_reservas():
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM inventario")
    items = cursor.fetchall()

    conexion.close()

    return render_template('reservas/index.html', inventario=items)


# ------------------ CLIENTES + RESERVAS ------------------
@app.route('/clientes')
def clientes():
    conexion = get_connection()
    cursor = conexion.cursor()

    # Clientes
    cursor.execute("SELECT * FROM clientes")
    clientes = cursor.fetchall()

    # Reservas BIEN ARMADAS
    cursor.execute("""
        SELECT 
            r.id AS reserva_id, 
            c.id AS cliente_id,
            c.nombre,
            c.apellido,
            c.telefono,

            SUBSTRING_INDEX(r.descripcion, ' x', 1) AS producto,
            SUBSTRING_INDEX(SUBSTRING_INDEX(r.descripcion, ' x', -1), ' =', 1) AS cantidad,
            SUBSTRING_INDEX(r.descripcion, 'L. ', -1) AS total

        FROM reservas r
        JOIN clientes c ON r.cliente_id = c.id
    """)
    reservas = cursor.fetchall()

    conexion.close()

    return render_template(
        'clientes/index.html',
        clientes=clientes,
        reservas=reservas
    )


# ------------------ AGREGAR CLIENTE ------------------
@app.route('/clientes/agregar', methods=['GET', 'POST'])
def agregar_cliente():
    if request.method == 'POST':
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        telefono = request.form['telefono']

        conexion = get_connection()
        cursor = conexion.cursor()

        cursor.execute(
            "INSERT INTO clientes (nombre, apellido, telefono) VALUES (%s, %s, %s)",
            (nombre, apellido, telefono)
        )

        conexion.commit()
        conexion.close()

        return redirect('/clientes')

    return render_template('clientes/agregar.html')


# ------------------ EDITAR CLIENTE ------------------
@app.route('/clientes/editar/<int:id>', methods=['GET', 'POST'])
def editar_cliente(id):
    conexion = get_connection()
    cursor = conexion.cursor()

    if request.method == 'POST':
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        telefono = request.form['telefono']

        cursor.execute(
            "UPDATE clientes SET nombre=%s, apellido=%s, telefono=%s WHERE id=%s",
            (nombre, apellido, telefono, id)
        )

        conexion.commit()
        conexion.close()
        return redirect('/clientes')

    cursor.execute("SELECT * FROM clientes WHERE id=%s", (id,))
    cliente = cursor.fetchone()

    conexion.close()

    return render_template('clientes/editar.html', cliente=cliente)


# ------------------ ELIMINAR CLIENTE ------------------
@app.route('/clientes/eliminar/<int:id>')
def eliminar_cliente(id):
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("DELETE FROM reservas WHERE cliente_id = %s", (id,))


    cursor.execute("DELETE FROM clientes WHERE id = %s", (id,))

    conexion.commit()
    conexion.close()

    return redirect('/clientes')

# ------------------ PROVEEDORES ------------------
@app.route('/proveedores')
def proveedores():
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM proveedores")
    datos = cursor.fetchall()

    conexion.close()

    return render_template('proveedores/index.html', proveedores=datos)

# ------------------ AGREGAR PROVEEDOR ------------------
@app.route('/proveedores/agregar', methods=['GET', 'POST'])
def agregar_proveedor():
    if request.method == 'POST':
        nombre = request.form['nombre']
        telefono = request.form['telefono']

        conexion = get_connection()
        cursor = conexion.cursor()

        cursor.execute(
            "INSERT INTO proveedores (nombre, telefono) VALUES (%s, %s)",
            (nombre, telefono)
        )

        conexion.commit()
        conexion.close()

        return redirect('/proveedores')

    return render_template('proveedores/agregar.html')

# ------------------ EDITAR PROVEEDOR ------------------
@app.route('/proveedores/editar/<int:id>', methods=['GET', 'POST'])
def editar_proveedor(id):
    conexion = get_connection()
    cursor = conexion.cursor()

    if request.method == 'POST':
        nombre = request.form['nombre']
        telefono = request.form['telefono']

        cursor.execute(
            "UPDATE proveedores SET nombre=%s, telefono=%s WHERE id=%s",
            (nombre, telefono, id)
        )

        conexion.commit()
        conexion.close()
        return redirect('/proveedores')

    cursor.execute("SELECT * FROM proveedores WHERE id=%s", (id,))
    proveedor = cursor.fetchone()

    conexion.close()

    return render_template('proveedores/editar.html', proveedor=proveedor)

# ------------------ ELIMINAR PROVEEDOR ------------------
@app.route('/proveedores/eliminar/<int:id>')
def eliminar_proveedor(id):
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("DELETE FROM proveedores WHERE id=%s", (id,))

    conexion.commit()
    conexion.close()

    return redirect('/proveedores')

# ------------------ RESERVAR ------------------
@app.route('/reservar/<int:id>', methods=['GET', 'POST'])
def reservar(id):
    conexion = get_connection()
    cursor = conexion.cursor()

    # Producto
    cursor.execute("SELECT * FROM inventario WHERE id=%s", (id,))
    producto = cursor.fetchone()

    if request.method == 'POST':
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        telefono = request.form['telefono']
        cantidad = int(request.form['cantidad'])

        # Guardar cliente
        cursor.execute(
            "INSERT INTO clientes (nombre, apellido, telefono) VALUES (%s, %s, %s)",
            (nombre, apellido, telefono)
        )

        cliente_id = cursor.lastrowid

        # Calcular total
        total = cantidad * float(producto['precio'])

        # Guardar reserva
        cursor.execute(
            "INSERT INTO reservas (cliente_id, descripcion) VALUES (%s, %s)",
            (cliente_id, f"{producto['nombre']} x{cantidad} = L. {total}")
        )

        conexion.commit()
        conexion.close()

        # 🔥 IMPORTANTE (TE ARREGLO TU PROBLEMA)
        return redirect('/reservas#inicio')

    conexion.close()
    return render_template('reservas/formulario.html', producto=producto)


# ------------------ VER DETALLE ------------------
@app.route('/reserva/<int:id>')
def ver_reserva(id):
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT 
            r.id,
            c.nombre,
            c.apellido,
            c.telefono,
            r.descripcion
        FROM reservas r
        JOIN clientes c ON r.cliente_id = c.id
        WHERE r.id = %s
    """, (id,))

    reserva = cursor.fetchone()

    conexion.close()

    return render_template('reservas/detalle.html', reserva=reserva)


# ------------------ RUN ------------------
if __name__ == "__main__":
    app.run(debug=True)