from app.models import Alumno, Tutor, Temporada, Categoria, Arancel, CuotaMensual, Recibo


def test_receipt_numbers_increment(client, app):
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
            db.session.add(Arancel(temporada_id=t.id, categoria_id=c.id, tipo='CUOTA', monto=10.0))
            db.session.commit()

        # create tutor and alumno
        tutor = Tutor(nombre='Rec Tutor', ci='7777')
        db.session.add(tutor)
        db.session.flush()
        a1 = Alumno(nombre='R1', ci='7001', tutor_id=tutor.id, categoria_id=c.id)
        a2 = Alumno(nombre='R2', ci='7002', tutor_id=tutor.id, categoria_id=c.id)
        db.session.add_all([a1, a2])
        db.session.commit()
        a1_id = a1.id
        a2_id = a2.id
        temporada_id = t.id
        # generate cuotas
        for alumno_id in (a1_id, a2_id):
            for mes in (1,):
                if not CuotaMensual.query.filter_by(alumno_id=alumno_id, temporada_id=temporada_id, mes=mes).first():
                    db.session.add(CuotaMensual(alumno_id=alumno_id, temporada_id=temporada_id, mes=mes, monto=10.0, estado='PENDIENTE'))
        db.session.commit()

    # pay first alumno month 1
    res1 = client.post(f'/pagos/cobrar/{a1_id}', data={'mes': '1', 'temporada_id': str(temporada_id), 'metodo':'EFECTIVO'}, follow_redirects=True)
    assert res1.status_code == 200
    # pay second alumno month 1
    res2 = client.post(f'/pagos/cobrar/{a2_id}', data={'mes': '1', 'temporada_id': str(temporada_id), 'metodo':'EFECTIVO'}, follow_redirects=True)
    assert res2.status_code == 200

    with app.app_context():
        r1 = Recibo.query.order_by(Recibo.id.asc()).first()
        r2 = Recibo.query.order_by(Recibo.id.desc()).first()
        assert r1 is not None and r2 is not None
        assert r1.numero != r2.numero
