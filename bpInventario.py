from flask import Blueprint, render_template, request, redirect
import pymysql

bp_inventario = Blueprint('inventario', __name__, url_prefix='/inventario')

def get_connection():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='',
        database='eventify_hn',
        cursorclass=pymysql.cursors.DictCursor
    )

@bp_inventario.route('/')
def index():
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM inventario")
    items = cursor.fetchall()

    conexion.close()

    return render_template('inventario/index.html', inventario=items)

@bp_inventario.route('/agregar', methods=['GET', 'POST'])
def agregar():
    if request.method == 'POST':
        try:
            nombre = request.form.get('nombre')
            descripcion = request.form.get('descripcion')
            cantidad = request.form.get('cantidad')
            precio = request.form.get('precio')

            if not nombre or not descripcion or not cantidad or not precio:
                return "Error: campos vacíos"

            cantidad = int(cantidad)
            precio = float(precio)

            conexion = get_connection()
            cursor = conexion.cursor()

            cursor.execute(
                "INSERT INTO inventario (nombre, descripcion, cantidad, precio) VALUES (%s, %s, %s, %s)",
                (nombre, descripcion, cantidad, precio)
            )

            conexion.commit()
            conexion.close()

            return redirect('/inventario')

        except Exception as e:
            return f"Error en inventario: {e}"

    return render_template('inventario/agregar.html')


@bp_inventario.route('/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    conexion = get_connection()
    cursor = conexion.cursor()

    if request.method == 'POST':
        nombre = request.form['nombre']
        descripcion = request.form['descripcion']
        cantidad = request.form['cantidad']
        precio = request.form['precio']

        cursor.execute(
            "UPDATE inventario SET nombre=%s, descripcion=%s, cantidad=%s, precio=%s WHERE id=%s",
            (nombre, descripcion, cantidad, precio, id)
        )

        conexion.commit()
        conexion.close()
        return redirect('/inventario')

    cursor.execute("SELECT * FROM inventario WHERE id=%s", (id,))
    item = cursor.fetchone()
    conexion.close()

    return render_template('inventario/editar.html', item=item)


@bp_inventario.route('/eliminar/<int:id>')
def eliminar(id):
    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("DELETE FROM inventario WHERE id=%s", (id,))
    conexion.commit()
    conexion.close()

    return redirect('/inventario')