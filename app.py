import os
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from pymongo import MongoClient
from bson.objectid import ObjectId
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "12345")

client = MongoClient('mongodb+srv://ianruiz:liongold.@kaambes.nhm5whb.mongodb.net/?appName=Cluster0')
db = client["kaambes"]
collection = db["usuarios"]

def logged_in():
    return "user_id" in session

def current_user():
    if not logged_in():
        return None
    return collection.find_one({"_id": ObjectId(session["user_id"])})

@app.route('/')
def home():
    contenidos = list(collection.find())
    return render_template("index.html", contenidos=contenidos, user=current_user())

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        nombre = request.form['nombre']
        email = request.form['email']
        password = request.form['password']
        if collection.find_one({"email": email}):
            flash("Ya existe una cuenta con ese correo.", "warning")
            return redirect(url_for('register'))
        hashed = generate_password_hash(password)
        user_id = collection.insert_one({
            "nombre": nombre,
            "email": email,
            "password": hashed,
            "role": "user"
        }).inserted_id
        session['user_id'] = str(user_id)
        flash("Registro exitoso. Bienvenido/a.", "success")
        return redirect(url_for('home'))
    return render_template("register.html")

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = collection.find_one({"email": email})
        if not user or not check_password_hash(user['password'], password):
            flash("Credenciales inválidas.", "danger")
            return redirect(url_for('login'))
        session['user_id'] = str(user['_id'])
        flash("Inicio de sesión correcto.", "success")
        return redirect(url_for('home'))
    return render_template("login.html")

@app.route('/logout')
def logout():
    session.clear()
    flash("Sesión cerrada.", "info")
    return redirect(url_for('home'))

@app.route('/usuarios')
def usuarios():
    if not logged_in():
        flash("Necesitas iniciar sesión para ver los usuarios.", "warning")
        return redirect(url_for('login'))
    q = request.args.get('q')
    if q:
        usuarios = list(collection.find({"nombre": {"$regex": q, "$options": "i"}}))
    else:
        usuarios = list(collection.find())
    return render_template("usuarios.html", usuarios=usuarios)

@app.route('/usuarios/editar/<id>', methods=['GET','POST'])
def editar_usuario(id):
    if not logged_in():
        return redirect(url_for('login'))
    usuario = collection.find_one({"_id": ObjectId(id)})
    if not usuario:
        flash("Usuario no encontrado.", "danger")
        return redirect(url_for('usuarios'))
    if request.method == 'POST':
        nombre = request.form['nombre']
        email = request.form['email']
        newpass = request.form.get('password')
        update = {"nombre": nombre, "email": email}
        if newpass:
            update["password"] = generate_password_hash(newpass)
        collection.update_one({"_id": ObjectId(id)}, {"$set": update})
        flash("Usuario actualizado.", "success")
        return redirect(url_for('usuarios'))
    return render_template("editar_usuario.html", usuario=usuario)

@app.route('/usuarios/eliminar/<id>', methods=['POST'])
def eliminar_usuario(id):
    if not logged_in():
        return redirect(url_for('login'))
    collection.delete_one({"_id": ObjectId(id)})
    flash("Usuario eliminado.", "info")
    return redirect(url_for('usuarios'))

@app.route('/contenidos')
def contenidos():
    if not logged_in():
        flash("Inicia sesión para administrar contenidos.", "warning")
        return redirect(url_for('login'))
    contenidos = list(collection.find())
    return render_template("contenidos.html", contenidos=contenidos)

@app.route('/contenidos/nuevo', methods=['GET','POST'])
def nuevo_contenido():
    if not logged_in():
        return redirect(url_for('login'))
    if request.method == 'POST':
        titulo = request.form['titulo']
        ruta = request.form['ruta']
        descripcion = request.form.get('descripcion', '')
        collection.insert_one({
            "titulo": titulo,
            "ruta": ruta,
            "descripcion": descripcion
        })
        flash("Contenido añadido.", "success")
        return redirect(url_for('contenidos'))
    return render_template("editar_contenido.html", contenido=None)

@app.route('/contenidos/editar/<id>', methods=['GET','POST'])
def editar_contenido(id):
    if not logged_in():
        return redirect(url_for('login'))
    contenido = collection.find_one({"_id": ObjectId(id)})
    if not contenido:
        flash("Contenido no encontrado.", "danger")
        return redirect(url_for('contenidos'))
    if request.method == 'POST':
        titulo = request.form['titulo']
        ruta = request.form['ruta']
        descripcion = request.form.get('descripcion', '')
        collection.update_one({"_id": ObjectId(id)}, {"$set": {
            "titulo": titulo, "ruta": ruta, "descripcion": descripcion
        }})
        flash("Contenido actualizado.", "success")
        return redirect(url_for('contenidos'))
    return render_template("editar_contenido.html", contenido=contenido)

@app.route('/contenidos/eliminar/<id>', methods=['POST'])
def eliminar_contenido(id):
    if not logged_in():
        return redirect(url_for('login'))
    collection.delete_one({"_id": ObjectId(id)})
    flash("Contenido eliminado.", "info")
    return redirect(url_for('contenidos'))

@app.route('/page/<slug>')
def page(slug):
    contenido = collection.find_one({"ruta": {"$regex": slug}})
    if contenido:
        ruta = contenido.get("ruta")
        return app.send_static_file(ruta.replace("static/", ""))
    flash("Página no encontrada.", "warning")
    return redirect(url_for('home'))

@app.route('/api/contenido', methods=['POST'])
def api_contenido():
    data = request.json
    if not data:
        return jsonify({"error":"No data"}), 400
    collection.insert_one(data)
    return jsonify({"msg":"Contenido guardado"}), 201

if __name__ == '__main__':
    app.run(debug=True)
