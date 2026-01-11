from app.models import Usuario


def login(client, username, password):
    return client.post('/auth/login', data={'username': username, 'password': password}, follow_redirects=True)


def test_roles_restriction_on_categoria_create(client, app):
    with app.app_context():
        from app.extensions import db
        # create operator
        if not Usuario.query.filter_by(username='operador').first():
            u = Usuario(username='operador', rol='operador')
            u.set_password('op')
            db.session.add(u)
        if not Usuario.query.filter_by(username='admin2').first():
            a = Usuario(username='admin2', rol='admin')
            a.set_password('ad')
            db.session.add(a)
        db.session.commit()

    # login as operator
    rv = login(client, 'operador', 'op')
    assert b'Iniciar sesi' in rv.data or rv.status_code == 200
    # operator tries to create category
    res = client.post('/categorias/nuevo', data={'anio': '2025', 'nombre':'X'}, follow_redirects=True)
    assert b'No autorizado' in res.data

    # login as admin
    rv = login(client, 'admin2', 'ad')
    res = client.post('/categorias/nuevo', data={'anio': '2025', 'nombre':'X'}, follow_redirects=True)
    assert b'Categoria creada' in res.data
