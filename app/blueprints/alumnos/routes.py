from flask import Blueprint, render_template, request, redirect, url_for, current_app, flash
from werkzeug.utils import secure_filename
from ...extensions import db
from ...models import Alumno, Tutor, DocumentoTipo, DocumentoAlumno, Temporada, Arancel, CuotaMensual, Categoria
from datetime import date
import os

alumnos_bp = Blueprint('alumnos', __name__, template_folder='templates')

@alumnos_bp.route('/')
def index():
    q = request.args.get('q')
    categoria_id = request.args.get('categoria_id')
    estado = request.args.get('estado')

    query = Alumno.query.join(Tutor, isouter=True)
    if q:
        term = f"%{q}%"
        query = query.filter((Alumno.nombre.ilike(term)) | (Alumno.ci.ilike(term)) | (Tutor.nombre.ilike(term)) | (Tutor.ci.ilike(term)))
    if categoria_id:
        query = query.filter(Alumno.categoria_id == int(categoria_id))
    if estado:
        query = query.filter(Alumno.estado == estado)

    alumnos = query.all()
    categorias = Categoria.query.all()
    return render_template('alumnos/list.html', alumnos=alumnos, categorias=categorias, q=q, categoria_id=categoria_id, estado=estado)

@alumnos_bp.route('/nuevo', methods=['GET','POST'])
def nuevo():
    if request.method == 'POST':
        nombre = request.form['nombre']
        ci = request.form.get('ci')
        fecha_nac = request.form.get('fecha_nac') or None
        tutor_nombre = request.form.get('tutor_nombre')
        tutor_ci = request.form.get('tutor_ci')
        categoria_id = request.form.get('categoria_id')

        tutor = Tutor.query.filter_by(ci=tutor_ci).first()
        if not tutor:
            tutor = Tutor(nombre=tutor_nombre, ci=tutor_ci)
            db.session.add(tutor)
            db.session.flush()

        alumno = Alumno(nombre=nombre, ci=ci, fecha_nac=fecha_nac or None, tutor_id=tutor.id, categoria_id=categoria_id)
        db.session.add(alumno)
        db.session.flush()

        # create default documentos (tipos existing in seed)
        tipos = DocumentoTipo.query.all()
        for t in tipos:
            d = DocumentoAlumno(alumno_id=alumno.id, documento_tipo_id=t.id, estado='PENDIENTE')
            db.session.add(d)

        # generate cuotas for active temporada
        temporada = Temporada.query.filter_by(activa=True).first()
        if temporada:
            # find cuota amount
            ar = Arancel.query.filter_by(temporada_id=temporada.id, categoria_id=categoria_id, tipo='CUOTA').first()
            monto = ar.monto if ar else 0.0
            for mes in range(1,13):
                cuota = CuotaMensual(alumno_id=alumno.id, temporada_id=temporada.id, mes=mes, monto=monto, estado='PENDIENTE')
                db.session.add(cuota)

        db.session.commit()
        flash('Alumno creado')
        return redirect(url_for('alumnos.index'))

    categorias = Categoria.query.all()
    return render_template('alumnos/create.html', categorias=categorias)

@alumnos_bp.route('/<int:id>')
def detalle(id):
    alumno = Alumno.query.get_or_404(id)
    return render_template('alumnos/detail.html', alumno=alumno)

@alumnos_bp.route('/<int:id>/documento/<int:doc_id>/upload', methods=['POST'])
def upload_documento(id, doc_id):
    alumno = Alumno.query.get_or_404(id)
    documento = DocumentoAlumno.query.get_or_404(doc_id)
    file = request.files.get('file')
    if not file:
        flash('No file')
        return redirect(url_for('alumnos.detalle', id=id))
    filename = secure_filename(file.filename)
    from ...utils import allowed_file
    if not allowed_file(filename, current_app.config.get('ALLOWED_EXTENSIONS', set())):
        flash('Extensión no permitida')
        return redirect(url_for('alumnos.detalle', id=id))
    unique = f"{alumno.id}_{doc_id}_{filename}"
    path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique)
    file.save(path)
    documento.archivo = unique
    documento.estado = 'RECIBIDO'
    documento.fecha_carga = date.today()
    db.session.commit()
    flash('Documento cargado')
    return redirect(url_for('alumnos.detalle', id=id))
