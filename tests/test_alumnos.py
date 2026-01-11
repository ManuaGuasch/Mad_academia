from app.models import Alumno, Categoria, Temporada, Arancel, CuotaMensual, Tutor


def test_create_alumno_generates_cuotas(client, app):
    # ensure temporada and categoria and arancel exist then create alumno via POST
    with app.app_context():
        from app.extensions import db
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
            db.session.add(Arancel(temporada_id=t.id, categoria_id=c.id, tipo='CUOTA', monto=100.0))
            db.session.commit()
        # capture primitive ids
        temporada_id = t.id
        categoria_id = c.id

    data = {
        'nombre': 'Pepito',
        'ci': '1234567',
        'tutor_nombre': 'Juan Tutor',
        'tutor_ci': '9876543',
        'categoria_id': str(categoria_id)
    }
    res = client.post('/alumnos/nuevo', data=data, follow_redirects=True)
    assert res.status_code == 200
    with app.app_context():
        a = Alumno.query.filter_by(ci='1234567').first()
        assert a is not None
        cuotas = CuotaMensual.query.filter_by(alumno_id=a.id, temporada_id=temporada_id).all()
        assert len(cuotas) == 12
        assert all(c.monto == 100.0 for c in cuotas)


def test_search_alumno_by_name_and_tutor(client, app):
    with app.app_context():
        from app.extensions import db
        # create tutor and alumno
        tutor = Tutor(nombre='Buscar Tutor', ci='5555')
        db.session.add(tutor)
        db.session.flush()
        alumno = Alumno(nombre='Buscar Niño', ci='4444', tutor_id=tutor.id)
        db.session.add(alumno)
        db.session.commit()

    # search by alumno name
    res = client.get('/alumnos/?q=Buscar')
    assert b'Buscar Ni' in res.data or b'Buscar Ni' in res.data
    # search by tutor ci
    res = client.get('/alumnos/?q=5555')
    assert b'Buscar Tutor' in res.data
