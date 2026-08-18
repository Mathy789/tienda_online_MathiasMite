from flask import Flask, render_template, request, redirect, url_for, flash, session
from auth import login_requerido, rol_requerido

app = Flask(__name__)
app.secret_key = 'clave_secreta_super_segura'

# ==========================================
# CLASES Y HERENCIA DE PRODUCTOS (POO)
# ==========================================

class Producto:
    def __init__(self, id, codigo, nombre, precio_base, stock, tipo):
        self.id = id
        self.codigo = codigo
        self.nombre = nombre
        self.precio_base = float(precio_base)
        self.stock = int(stock)
        self.tipo = tipo

    def precio_final(self):
        return self.precio_base


class ProductoFisico(Producto):
    def __init__(self, id, codigo, nombre, precio_base, stock, costo_envio=5.0):
        super().__init__(id, codigo, nombre, precio_base, stock, "fisico")
        self.costo_envio = float(costo_envio)

    def precio_final(self):
        return self.precio_base + self.costo_envio


class ProductoDigital(Producto):
    def __init__(self, id, codigo, nombre, precio_base, stock, comision_plataforma=2.0):
        super().__init__(id, codigo, nombre, precio_base, stock, "digital")
        self.comision_plataforma = float(comision_plataforma)

    def precio_final(self):
        return self.precio_base + self.comision_plataforma


class ProductoPerecible(Producto):
    def __init__(self, id, codigo, nombre, precio_base, stock, descuento_vencimiento=0.10):
        super().__init__(id, codigo, nombre, precio_base, stock, "perecible")
        self.descuento_vencimiento = float(descuento_vencimiento)

    def precio_final(self):
        return self.precio_base * (1 - self.descuento_vencimiento)


# ==========================================
# BASE DE DATOS EN MEMORIA (DATOS DE PRUEBA)
# ==========================================

productos_db = [
    ProductoFisico(1, "FIS001", "Audífonos Bluetooth", 20.75, 40, costo_envio=5.0),
    ProductoDigital(2, "DIG001", "Curso de Python Avanzado", 38.00, 999, comision_plataforma=2.0),
    ProductoPerecible(3, "PER001", "Caja de fresas orgánicas", 4.44, 15, descuento_vencimiento=0.10),
    ProductoFisico(4, "1234", "Samsung S26", 345.47, 5, costo_envio=5.0)
]


# ==========================================
# RUTAS PRINCIPALES Y AUTENTICACIÓN
# ==========================================

@app.route("/")
def inicio():
    return render_template("index.html", productos=productos_db)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        if email == "admin@tienda.com" and password == "admin123":
            session["usuario_id"] = 1
            session["usuario_nombre"] = "Administrador"
            session["usuario_rol"] = "admin"
            flash("Bienvenido Administrador", "success")
            return redirect(url_for("inicio"))
        elif email == "cliente@tienda.com" and password == "cliente123":
            session["usuario_id"] = 2
            session["usuario_nombre"] = "Cliente Ejemplo"
            session["usuario_rol"] = "cliente"
            flash("Sesión iniciada correctamente", "success")
            return redirect(url_for("inicio"))
        else:
            flash("Credenciales incorrectas", "danger")

    return render_template("login.html")


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        flash("Usuario registrado exitosamente. Por favor inicia sesión.", "success")
        return redirect(url_for("login"))
    return render_template("registro.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Has cerrado sesión.", "info")
    return redirect(url_for("inicio"))


# ==========================================
# RUTAS DE PRODUCTOS (DETALLE Y GESTIÓN)
# ==========================================

@app.route("/productos/<int:producto_id>")
def detalle_producto(producto_id):
    producto = next((p for p in productos_db if p.id == producto_id), None)
    if not producto:
        flash("Producto no encontrado", "danger")
        return redirect(url_for("inicio"))
    return render_template("detalle.html", producto=producto)


@app.route("/productos/nuevo/fisico", methods=["GET", "POST"])
@rol_requerido("admin")
def nuevo_producto_fisico():
    if request.method == "POST":
        nuevo_id = max([p.id for p in productos_db], default=0) + 1
        nuevo = ProductoFisico(
            id=nuevo_id,
            codigo=request.form.get("codigo"),
            nombre=request.form.get("nombre"),
            precio_base=request.form.get("precio_base", 0),
            stock=request.form.get("stock", 0),
            costo_envio=request.form.get("costo_envio", 5.0)
        )
        productos_db.append(nuevo)
        flash("Producto físico agregado con éxito", "success")
        return redirect(url_for("inicio"))
    return render_template("nuevo_producto.html", tipo="Físico")


@app.route("/productos/nuevo/digital", methods=["GET", "POST"])
@rol_requerido("admin")
def nuevo_producto_digital():
    if request.method == "POST":
        nuevo_id = max([p.id for p in productos_db], default=0) + 1
        nuevo = ProductoDigital(
            id=nuevo_id,
            codigo=request.form.get("codigo"),
            nombre=request.form.get("nombre"),
            precio_base=request.form.get("precio_base", 0),
            stock=request.form.get("stock", 0),
            comision_plataforma=request.form.get("comision", 2.0)
        )
        productos_db.append(nuevo)
        flash("Producto digital agregado con éxito", "success")
        return redirect(url_for("inicio"))
    return render_template("nuevo_producto.html", tipo="Digital")


@app.route("/productos/nuevo/perecible", methods=["GET", "POST"])
@rol_requerido("admin")
def nuevo_producto_perecible():
    if request.method == "POST":
        nuevo_id = max([p.id for p in productos_db], default=0) + 1
        nuevo = ProductoPerecible(
            id=nuevo_id,
            codigo=request.form.get("codigo"),
            nombre=request.form.get("nombre"),
            precio_base=request.form.get("precio_base", 0),
            stock=request.form.get("stock", 0),
            descuento_vencimiento=request.form.get("descuento", 0.10)
        )
        productos_db.append(nuevo)
        flash("Producto perecible agregado con éxito", "success")
        return redirect(url_for("inicio"))
    return render_template("nuevo_producto.html", tipo="Perecible")


@app.route("/productos/<int:producto_id>/editar", methods=["GET", "POST"])
@rol_requerido("admin")
def editar_producto(producto_id):
    producto = next((p for p in productos_db if p.id == producto_id), None)
    if not producto:
        flash("Producto no encontrado", "danger")
        return redirect(url_for("inicio"))

    if request.method == "POST":
        producto.nombre = request.form.get("nombre")
        producto.precio_base = float(request.form.get("precio_base"))
        producto.stock = int(request.form.get("stock"))
        flash("Producto actualizado correctamente", "success")
        return redirect(url_for("detalle_producto", producto_id=producto.id))

    return render_template("editar_producto.html", producto=producto)


@app.route("/productos/<int:producto_id>/eliminar", methods=["POST"])
@rol_requerido("admin")
def eliminar_producto(producto_id):
    global productos_db
    productos_db = [p for p in productos_db if p.id != producto_id]
    flash("Producto eliminado correctamente.", "warning")
    return redirect(url_for("inicio"))


# ==========================================
# RUTAS DEL CARRITO DE COMPRAS
# ==========================================

@app.route("/carrito/agregar/<int:producto_id>", methods=["POST"])
def agregar_carrito(producto_id):
    producto = next((p for p in productos_db if p.id == producto_id), None)
    if not producto:
        flash("Producto no encontrado", "danger")
        return redirect(url_for("inicio"))

    carrito = session.get("carrito", {})
    clave = str(producto_id)
    carrito[clave] = carrito.get(clave, 0) + 1
    session["carrito"] = carrito

    flash(f"'{producto.nombre}' agregado al carrito.", "success")
    return redirect(request.referrer or url_for("inicio"))


@app.route("/carrito")
def ver_carrito():
    carrito = session.get("carrito", {})
    items = []
    total = 0.0

    for clave, cantidad in carrito.items():
        producto = next((p for p in productos_db if p.id == int(clave)), None)
        if producto:
            subtotal = producto.precio_final() * cantidad
            total += subtotal
            items.append({
                "producto": producto,
                "cantidad": cantidad,
                "subtotal": subtotal
            })

    return render_template("carrito.html", items=items, total=total)


@app.route("/carrito/eliminar/<int:producto_id>", methods=["POST"])
def eliminar_carrito(producto_id):
    carrito = session.get("carrito", {})
    clave = str(producto_id)

    if clave in carrito:
        del carrito[clave]
        session["carrito"] = carrito
        flash("Producto quitado del carrito.", "success")

    return redirect(url_for("ver_carrito"))


if __name__ == "__main__":
    app.run(debug=True)