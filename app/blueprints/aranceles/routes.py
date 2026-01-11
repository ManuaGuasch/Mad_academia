from flask import Blueprint, render_template, request, redirect, url_for, flash
from ...extensions import db
from ...models import Arancel, Temporada, Categoria
from ...utils import require_role

aranceles_bp = Blueprint('aranceles', __name__, template_folder='templates')

@aranceles_bp.route('/')
def index():
    aranceles = Arancel.query.all()
    return render_template('aranceles/list.html', aranceles=aranceles)

@aranceles_bp.route('/nuevo', methods=['GET','POST'])
@require_role('admin')
def nuevo():
    if request.method == 'POST':
        temporada_id = request.form.get('temporada_id')
        categoria_id = request.form.get('categoria_id')
        tipo = request.form.get('tipo')
        monto = float(request.form.get('monto') or 0)
        a = Arancel(temporada_id=temporada_id, categoria_id=categoria_id, tipo=tipo, monto=monto)
        db.session.add(a)
        db.session.commit()
        flash('Arancel creado')
        return redirect(url_for('aranceles.index'))

    temporadas = Temporada.query.all()
    categorias = Categoria.query.all()
    return render_template('aranceles/create.html', temporadas=temporadas, categorias=categorias)
