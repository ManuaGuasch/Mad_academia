from flask import Blueprint, render_template
from ...models import Alumno, Pago

main_bp = Blueprint('main', __name__, template_folder='templates')

@main_bp.route('/')
def index():
    alumnos = Alumno.query.count()
    pagos = Pago.query.count()
    return render_template('dashboard.html', alumnos=alumnos, pagos=pagos)
