from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from ...extensions import db
from ...models import Alumno, CuotaMensual, Pago, PagoDetalle, Recibo, generar_numero_recibo
from datetime import datetime

pagos_bp = Blueprint('pagos', __name__, template_folder='templates')

@pagos_bp.route('/')
def index():
    from ...models import Alumno
    alumnos = Alumno.query.all()
    return render_template('pagos/index.html', alumnos=alumnos)

@pagos_bp.route('/cobrar/<int:alumno_id>', methods=['GET','POST'])
def cobrar(alumno_id):
    alumno = Alumno.query.get_or_404(alumno_id)
    if request.method == 'POST':
        meses = request.form.getlist('mes')
        inscripcion = request.form.get('inscripcion')
        metodo = request.form.get('metodo')
        referencia = request.form.get('referencia')
        observacion = request.form.get('observacion')
        temporada_id = request.form.get('temporada_id')
        temporada_id = int(temporada_id) if temporada_id else None

        # validate no duplicated payments for the same month
        selected = [int(m) for m in meses]
        existing = CuotaMensual.query.filter(CuotaMensual.alumno_id==alumno_id, CuotaMensual.mes.in_(selected), CuotaMensual.temporada_id==temporada_id, CuotaMensual.estado=='PAGADO').all()
        if existing:
            flash('Algunas cuotas ya están pagadas')
            return redirect(url_for('pagos.cobrar', alumno_id=alumno_id))

        total = 0
        pago = Pago(alumno_id=alumno_id, temporada_id=temporada_id, metodo=metodo, referencia=referencia, observacion=observacion)
        db.session.add(pago)
        db.session.flush()

        for m in selected:
            cuota = CuotaMensual.query.filter_by(alumno_id=alumno_id, temporada_id=temporada_id, mes=m).first()
            if cuota and cuota.estado != 'PAGADO':
                detalle = PagoDetalle(pago_id=pago.id, concepto='CUOTA', mes=m, monto=cuota.monto)
                db.session.add(detalle)
                cuota.estado = 'PAGADO'
                total += cuota.monto

        if inscripcion:
            # check duplicate inscription? Assuming stored as PagoDetalle with concepto INSCRIPCION
            from ...models import Arancel
            # get amount from arancel
            ar = Arancel.query.filter_by(temporada_id=temporada_id, categoria_id=alumno.categoria_id, tipo='INSCRIPCION').first()
            monto_ins = ar.monto if ar else 0
            detalle = PagoDetalle(pago_id=pago.id, concepto='INSCRIPCION', mes=None, monto=monto_ins)
            db.session.add(detalle)
            total += monto_ins

        pago.total = total
        # create recibo
        series = current_app.config.get('RECEIPT_SERIES', '001-001')
        num = generar_numero_recibo(db.session, series)
        recibo = Recibo(pago_id=pago.id, numero=num, recibido_de=alumno.tutor.nombre if alumno.tutor else '', ci_ruc=alumno.tutor.ci if alumno.tutor else '')
        db.session.add(recibo)

        db.session.commit()
        return redirect(url_for('pagos.recibo', id=recibo.id))

    # GET: display form
    temporadas = [c for c in alumno.cuotas]
    temporadas = list(set([c.temporada_id for c in alumno.cuotas]))
    # for simplicity find active temporada
    from ...models import Temporada
    temporada_act = Temporada.query.filter_by(activa=True).first()
    cuotas = CuotaMensual.query.filter_by(alumno_id=alumno_id, temporada_id=temporada_act.id).all() if temporada_act else []
    return render_template('pagos/cobrar.html', alumno=alumno, cuotas=cuotas, temporada=temporada_act)

@pagos_bp.route('/recibo/<int:id>')
def recibo(id):
    r = Recibo.query.get_or_404(id)
    return render_template('pagos/recibo.html', recibo=r)
