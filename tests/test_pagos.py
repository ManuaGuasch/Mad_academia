from app.models import Alumno, Categoria, Temporada, Arancel, CuotaMensual, Tutor, Pago, Recibo


def test_pago_generates_recibo_and_marks_cuotas(client, app):
    with app.app_context():
        from app.extensions import db
        # ensure temporada and categoria and arancel
        t = Temporada.query.filter_by(activa=True).first()
        if not t:
            t = Temporada(anio=2026, activa=True)
            db.session.add(t)
            db.session.commit()
        c = Categoria.query.first()
        if not c:
            c = Categoria(anio=2010, nombre='2010')
            db.session.add(c)
            db.session.commit()
        if not Arancel.query.filter_by(temporada_id=t.id, categoria_id=c.id, tipo='CUOTA').first():
            db.session.add(Arancel(temporada_id=t.id, categoria_id=c.id, tipo='CUOTA', monto=50.0))
            db.session.commit()

        # create tutor and alumno
        tutor = Tutor(nombre='Pago Tutor', ci='8888')
        db.session.add(tutor)
        db.session.flush()
        alumno = Alumno(nombre='AlumnoPago', ci='9999', tutor_id=tutor.id, categoria_id=c.id)
        db.session.add(alumno)
        db.session.commit()

        # generate cuotas manually if not present
        cuotas = CuotaMensual.query.filter_by(alumno_id=alumno.id, temporada_id=t.id).all()
        if not cuotas:
            for mes in range(1,13):
                db.session.add(CuotaMensual(alumno_id=alumno.id, temporada_id=t.id, mes=mes, monto=50.0, estado='PENDIENTE'))
            db.session.commit()
        alumno_id = alumno.id
        temporada_id = t.id

    # pay month 1
    res = client.post(f'/pagos/cobrar/{alumno_id}', data={'mes': '1', 'temporada_id': str(temporada_id), 'metodo':'EFECTIVO'}, follow_redirects=True)
    assert res.status_code == 200
    with app.app_context():
        cuota1 = CuotaMensual.query.filter_by(alumno_id=alumno_id, temporada_id=temporada_id, mes=1).first()
        assert cuota1.estado == 'PAGADO'
        pago = Pago.query.filter_by(alumno_id=alumno_id).order_by(Pago.id.desc()).first()
        assert pago is not None
        recibo = Recibo.query.filter_by(pago_id=pago.id).first()
        assert recibo is not None

def test_prevent_duplicate_cuota_payment(client, app):
    with app.app_context():
        from app.extensions import db
        t = Temporada.query.filter_by(activa=True).first()
        c = Categoria.query.first()
        tutor = Tutor.query.filter_by(ci='8888').first()
        if not tutor:
            tutor = Tutor(nombre='Pago Tutor', ci='8888')
            db.session.add(tutor)
            db.session.flush()
        alumno = Alumno.query.filter_by(ci='9999').first()
        if not alumno:
            alumno = Alumno(nombre='AlumnoPago', ci='9999', tutor_id=tutor.id, categoria_id=c.id)
            db.session.add(alumno)
            db.session.commit()
            for mes in range(1,13):
                db.session.add(CuotaMensual(alumno_id=alumno.id, temporada_id=t.id, mes=mes, monto=50.0, estado='PENDIENTE'))
            db.session.commit()
        # ensure month 2 is set to PAGADO
        cuota2 = CuotaMensual.query.filter_by(alumno_id=alumno.id, temporada_id=t.id, mes=2).first()
        if not cuota2 or cuota2.estado != 'PAGADO':
            if not cuota2:
                cuota2 = CuotaMensual(alumno_id=alumno.id, temporada_id=t.id, mes=2, monto=50.0, estado='PAGADO')
                db.session.add(cuota2)
            else:
                cuota2.estado = 'PAGADO'
            db.session.commit()
        alumno_id = alumno.id
        temporada_id = t.id

    res = client.post(f'/pagos/cobrar/{alumno_id}', data={'mes': '2', 'temporada_id': str(temporada_id), 'metodo':'EFECTIVO'}, follow_redirects=True)
    assert b'Algunas cuotas ya est' in res.data or b'Algunas cuotas' in res.data
