from app import create_app
from app.extensions import db
from app.models import Usuario, Categoria, DocumentoTipo, Temporada

app = create_app()

with app.app_context():
    db.create_all()
    if not Usuario.query.filter_by(username='admin').first():
        u = Usuario(username='admin', rol='admin')
        u.set_password('admin')
        db.session.add(u)
    # categories 2010-2016
    for anio in range(2010, 2017):
        if not Categoria.query.filter_by(anio=anio).first():
            c = Categoria(anio=anio, nombre=str(anio))
            db.session.add(c)
    # document types
    tipos = ['CI TUTOR', 'AUTORIZACION', 'FOTO CARNET', 'FICHA AFOFBCAM']
    for t in tipos:
        if not DocumentoTipo.query.filter_by(nombre=t).first():
            db.session.add(DocumentoTipo(nombre=t))
    # default temporada
    if not Temporada.query.filter_by(anio=2026).first():
        t = Temporada(anio=2026, activa=True)
        db.session.add(t)
    db.session.commit()
    print('Seeds aplicadas')
