from flask import render_template, request, redirect, url_for, flash
from ...extensions import db
from ...models import Categoria
from ...utils import require_role
from . import categorias_bp

@categorias_bp.route('/')
def index():
    categorias = Categoria.query.all()
    return render_template('categorias/list.html', categorias=categorias)

@categorias_bp.route('/nuevo', methods=['GET','POST'])
@require_role('admin')
def nuevo():
    if request.method == 'POST':
        anio = request.form.get('anio')
        nombre = request.form.get('nombre') or anio
        c = Categoria(anio=anio, nombre=nombre)
        db.session.add(c)
        db.session.commit()
        flash('Categoria creada')
        return redirect(url_for('categorias.index'))
    return render_template('categorias/create.html')
