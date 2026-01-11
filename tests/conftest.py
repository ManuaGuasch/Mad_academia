import os, sys
# ensure project root is on sys.path so tests can import `app`
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from app import create_app
from app.extensions import db as _db
from app.models import Usuario, Categoria, DocumentoTipo, Temporada

@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False

    with app.app_context():
        _db.create_all()
        if not Usuario.query.filter_by(username='testadmin').first():
            u = Usuario(username='testadmin', rol='admin')
            u.set_password('test')
            _db.session.add(u)
        if not Categoria.query.first():
            _db.session.add(Categoria(anio=2010, nombre='2010'))
        if not DocumentoTipo.query.first():
            _db.session.add(DocumentoTipo(nombre='CI TUTOR'))
        if not Temporada.query.filter_by(activa=True).first():
            _db.session.add(Temporada(anio=2026, activa=True))
        _db.session.commit()

    yield app

    with app.app_context():
        _db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()
