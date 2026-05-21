import os
from flask import Flask, request, render_template, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'zoonosis_alberdi_2026')

# Configuración de Base de Datos y Subida de Archivos
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///zoonosis.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Calculamos la ruta exacta donde está instalado tu sistema
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# Obligamos a que guarde siempre ahí adentro
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['ALLOWED_EXTENSIONS'] = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
db = SQLAlchemy(app)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# --- MODELOS RELACIONALES ---

class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

class Paciente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    especie = db.Column(db.String(50), nullable=False) # 👈 NUEVO CAMPO AÑADIDO
    raza = db.Column(db.String(100), nullable=False)
    edad = db.Column(db.Integer, nullable=False)
    color = db.Column(db.String(50), nullable=False)
    genero = db.Column(db.String(20), nullable=False)
    dueno = db.Column(db.String(100), nullable=False)
    direccion = db.Column(db.String(200), nullable=False)
    mail = db.Column(db.String(100), nullable=False)
    telefono = db.Column(db.String(50), nullable=False)
    consultas = db.relationship('Consulta', backref='paciente', lazy=True, cascade="all, delete-orphan")

class Consulta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    seccion = db.Column(db.String(100), nullable=False)
    motivo = db.Column(db.String(200), nullable=False)
    historia = db.Column(db.Text, nullable=False)
    adjunto = db.Column(db.String(255), nullable=True)
    mes = db.Column(db.Integer, nullable=False)
    anio = db.Column(db.Integer, nullable=False)
    fecha_formateada = db.Column(db.String(20), nullable=False)

with app.app_context():
    db.create_all()
    if not Usuario.query.first():
        usuarios_por_defecto = [
            Usuario(username='estela', password=generate_password_hash('judiciales123')),
            Usuario(username='maria', password=generate_password_hash('etologia123')),
            Usuario(username='andrea', password=generate_password_hash('clinica123')),
            Usuario(username='zoonosis', password=generate_password_hash('admin'))
        ]
        db.session.bulk_save_objects(usuarios_por_defecto)
        db.session.commit()

# --- RUTAS ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        usuario_ingresado = request.form.get('usuario')
        password_ingresado = request.form.get('password')
        usuario_db = Usuario.query.filter_by(username=usuario_ingresado).first()
        if usuario_db and check_password_hash(usuario_db.password, password_ingresado):
            session['usuario'] = usuario_db.username
            return redirect(url_for('inicio'))
        else:
            error = 'Usuario o contraseña incorrectos.'
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.pop('usuario', None)
    return redirect(url_for('login'))

@app.route('/')
def inicio():
    if 'usuario' not in session:
        return redirect(url_for('login'))

    anio_actual = datetime.now().year
    meses_nombres = {
        1: 'Ene', 2: 'Feb', 3: 'Mar', 4: 'Abr', 5: 'May', 6: 'Jun',
        7: 'Jul', 8: 'Ago', 9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Dic'
    }

    conteo_meses = {mes: 0 for mes in meses_nombres.values()}
    todas_consultas = Consulta.query.filter_by(anio=anio_actual).all()
    for c in todas_consultas:
        nombre_mes = meses_nombres.get(c.mes)
        if nombre_mes:
            conteo_meses[nombre_mes] += 1

    page_jud = request.args.get('page_jud', 1, type=int)
    page_eto = request.args.get('page_eto', 1, type=int)
    page_cli = request.args.get('page_cli', 1, type=int)
    tab_activa = request.args.get('tab', 'judiciales')

    paginado_jud = Consulta.query.filter_by(seccion='Animales Judicializados (Estela)')\
        .order_by(Consulta.id.desc()).paginate(page=page_jud, per_page=5, error_out=False)

    paginado_eto = Consulta.query.filter_by(seccion='Etología (María De La Paz Salinas)')\
        .order_by(Consulta.id.desc()).paginate(page=page_eto, per_page=5, error_out=False)

    paginado_cli = Consulta.query.filter_by(seccion='Médica Clínica (Andrea De Salas Blanco)')\
        .order_by(Consulta.id.desc()).paginate(page=page_cli, per_page=5, error_out=False)

    return render_template(
        'index.html',
        anio_actual=anio_actual,
        conteo_meses=conteo_meses,
        jud_items=paginado_jud.items, paginado_jud=paginado_jud,
        eto_items=paginado_eto.items, paginado_eto=paginado_eto,
        cli_items=paginado_cli.items, paginado_cli=paginado_cli,
        tab_activa=tab_activa
    )

@app.route('/registrar', methods=['POST'])
def registrar():
    if 'usuario' not in session:
        return redirect(url_for('login'))

    fecha_actual = datetime.now()
    seccion = request.form.get('seccion')

    nuevo_paciente = Paciente(
        nombre = request.form.get('nombre'),
        especie = request.form.get('especie'), # 👈 PROCESA EL NUEVO CAMPO ESPECIE
        raza = request.form.get('raza'), edad = request.form.get('edad'),
        color = request.form.get('color'), genero = request.form.get('genero'),
        dueno = request.form.get('dueno'), direccion = request.form.get('direccion'),
        mail = request.form.get('mail'), telefono = request.form.get('telefono')
    )
    db.session.add(nuevo_paciente)
    db.session.commit()

    nombre_archivo = None
    if 'file' in request.files:
        file = request.files['file']
        if file and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            nombre_archivo = f"{int(fecha_actual.timestamp())}_{filename}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], nombre_archivo))

    nueva_consulta = Consulta(
        paciente_id = nuevo_paciente.id, seccion = seccion,
        motivo = request.form.get('motivo'), historia = request.form.get('historia'),
        adjunto = nombre_archivo, mes = fecha_actual.month, anio = fecha_actual.year,
        fecha_formateada = fecha_actual.strftime("%d/%m/%Y")
    )
    db.session.add(nueva_consulta)
    db.session.commit()

    target_tab = 'judiciales' if 'Estela' in seccion else ('etologia' if 'María' in seccion else 'clinica')
    return redirect(url_for('inicio', tab=target_tab))

@app.route('/continuar_consulta/<int:paciente_id>', methods=['POST'])
def continuar_consulta(paciente_id):
    if 'usuario' not in session:
        return redirect(url_for('login'))

    fecha_actual = datetime.now()
    seccion_nueva = request.form.get('seccion_nueva')

    nombre_archivo = None
    if 'file' in request.files:
        file = request.files['file']
        if file and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            nombre_archivo = f"{int(fecha_actual.timestamp())}_{filename}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], nombre_archivo))

    nueva_consulta = Consulta(
        paciente_id = paciente_id, seccion = seccion_nueva,
        motivo = request.form.get('motivo_nuevo'), historia = request.form.get('historia_nueva'),
        adjunto = nombre_archivo, mes = fecha_actual.month, anio = fecha_actual.year,
        fecha_formateada = fecha_actual.strftime("%d/%m/%Y")
    )
    db.session.add(nueva_consulta)
    db.session.commit()

    target_tab = 'judiciales' if 'Estela' in seccion_nueva else ('etologia' if 'María' in seccion_nueva else 'clinica')
    return redirect(url_for('inicio', tab=target_tab))

@app.route('/eliminar/<int:id>')
def eliminar(id):
    if 'usuario' not in session:
        return redirect(url_for('login'))

    consulta = Consulta.query.get_or_404(id)
    seccion = consulta.seccion
    db.session.delete(consulta)
    db.session.commit()

    target_tab = 'judiciales' if 'Estela' in seccion else ('etologia' if 'María' in seccion else 'clinica')
    return redirect(url_for('inicio', tab=target_tab))


@app.route('/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    if 'usuario' not in session:
        return redirect(url_for('login'))

    consulta = Consulta.query.get_or_404(id)
    paciente = consulta.paciente # Traemos también al paciente

    if request.method == 'POST':
        # Actualizamos la Consulta
        consulta.seccion = request.form.get('seccion')
        consulta.motivo = request.form.get('motivo')
        consulta.historia = request.form.get('historia')

        # Actualizamos al Paciente
        paciente.nombre = request.form.get('nombre')
        paciente.especie = request.form.get('especie')
        paciente.raza = request.form.get('raza')
        paciente.edad = request.form.get('edad')
        paciente.color = request.form.get('color')
        paciente.genero = request.form.get('genero')
        paciente.dueno = request.form.get('dueno')
        paciente.direccion = request.form.get('direccion')
        paciente.mail = request.form.get('mail')
        paciente.telefono = request.form.get('telefono')

        db.session.commit()

        target_tab = 'judiciales' if 'Estela' in consulta.seccion else ('etologia' if 'María' in consulta.seccion else 'clinica')
        return redirect(url_for('inicio', tab=target_tab))

    return render_template('editar.html', consulta=consulta, paciente=paciente)

@app.route('/reporte/<int:mes_id>')
def reporte(mes_id):
    if 'usuario' not in session:
        return redirect(url_for('login'))

    anio_actual = datetime.now().year
    meses_nombres = {
        1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril', 5: 'Mayo', 6: 'Junio',
        7: 'Julio', 8: 'Agosto', 9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'
    }
    nombre_mes = meses_nombres.get(mes_id, "Mes Desconocido")

    # Filtramos todas las consultas que coincidan con el mes y el año
    consultas_mes = Consulta.query.filter_by(mes=mes_id, anio=anio_actual).order_by(Consulta.id.desc()).all()

    return render_template('reporte.html', consultas=consultas_mes, mes_nombre=nombre_mes, anio=anio_actual)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)