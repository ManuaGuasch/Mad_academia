from flask import Blueprint, render_template, request
from ...models import Alumno, CuotaMensual, Pago

reportes_bp = Blueprint('reportes', __name__, template_folder='templates')

@reportes_bp.route('/')
def index():
    # minimal report overview
    deuda_por_alumno = []
    alumnos = Alumno.query.all()
    for a in alumnos:
        pendientes = CuotaMensual.query.filter_by(alumno_id=a.id, estado='PENDIENTE').all()
        total = sum([p.monto for p in pendientes])
        deuda_por_alumno.append({'alumno': a, 'total': total})
    return render_template('reportes/index.html', deuda=deuda_por_alumno)
