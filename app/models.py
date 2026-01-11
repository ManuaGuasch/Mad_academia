from datetime import date, datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from .extensions import db

class Usuario(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    rol = db.Column(db.String(20), default='operador')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Categoria(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    anio = db.Column(db.Integer, nullable=False)
    nombre = db.Column(db.String(80))
    aranceles = db.relationship('Arancel', backref='categoria', lazy=True)

class Tutor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(150), nullable=False)
    ci = db.Column(db.String(20), unique=True)
    telefono = db.Column(db.String(50))
    direccion = db.Column(db.String(200))
    alumnos = db.relationship('Alumno', backref='tutor', lazy=True)

class Alumno(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(150), nullable=False)
    ci = db.Column(db.String(20), unique=True)
    fecha_nac = db.Column(db.Date)
    categoria_id = db.Column(db.Integer, db.ForeignKey('categoria.id'))
    tutor_id = db.Column(db.Integer, db.ForeignKey('tutor.id'))
    estado = db.Column(db.String(20), default='activo')
    documentos = db.relationship('DocumentoAlumno', backref='alumno', lazy=True)
    cuotas = db.relationship('CuotaMensual', backref='alumno', lazy=True)

class DocumentoTipo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)

class DocumentoAlumno(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    alumno_id = db.Column(db.Integer, db.ForeignKey('alumno.id'))
    documento_tipo_id = db.Column(db.Integer, db.ForeignKey('documento_tipo.id'))
    archivo = db.Column(db.String(200))
    estado = db.Column(db.String(20), default='PENDIENTE')
    fecha_carga = db.Column(db.DateTime)
    vence_el = db.Column(db.Date)
    tipo = db.relationship('DocumentoTipo')

class Temporada(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    anio = db.Column(db.Integer, nullable=False)
    activa = db.Column(db.Boolean, default=False)

class Arancel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    temporada_id = db.Column(db.Integer, db.ForeignKey('temporada.id'))
    categoria_id = db.Column(db.Integer, db.ForeignKey('categoria.id'))
    tipo = db.Column(db.String(20)) # INSCRIPCION | CUOTA
    monto = db.Column(db.Float, default=0.0)
    temporada = db.relationship('Temporada')

class CuotaMensual(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    alumno_id = db.Column(db.Integer, db.ForeignKey('alumno.id'))
    temporada_id = db.Column(db.Integer, db.ForeignKey('temporada.id'))
    mes = db.Column(db.Integer)
    monto = db.Column(db.Float)
    estado = db.Column(db.String(20), default='PENDIENTE')
    fecha_venc = db.Column(db.Date)
    __table_args__ = (db.UniqueConstraint('alumno_id', 'temporada_id', 'mes', name='_alumno_temporada_mes_uc'),)

class Pago(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    alumno_id = db.Column(db.Integer, db.ForeignKey('alumno.id'))
    temporada_id = db.Column(db.Integer, db.ForeignKey('temporada.id'))
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    total = db.Column(db.Float)
    metodo = db.Column(db.String(50))
    referencia = db.Column(db.String(150))
    observacion = db.Column(db.String(250))
    detalles = db.relationship('PagoDetalle', backref='pago', lazy=True)
    recibo = db.relationship('Recibo', backref='pago', uselist=False)

class PagoDetalle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    pago_id = db.Column(db.Integer, db.ForeignKey('pago.id'))
    concepto = db.Column(db.String(50)) # INSCRIPCION | CUOTA
    mes = db.Column(db.Integer, nullable=True)
    monto = db.Column(db.Float)

class Recibo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    pago_id = db.Column(db.Integer, db.ForeignKey('pago.id'))
    numero = db.Column(db.String(40), unique=True)
    fecha_emision = db.Column(db.DateTime, default=datetime.utcnow)
    recibido_de = db.Column(db.String(200))
    ci_ruc = db.Column(db.String(50))

from sqlalchemy import func

def generar_numero_recibo(session, series_prefix):
    last = session.query(Recibo).order_by(Recibo.id.desc()).first()
    if not last or not last.numero:
        n = 1
    else:
        try:
            n = int(last.numero.split('-')[-1]) + 1
        except Exception:
            n = last.id + 1
    return f"{series_prefix}-{n:07d}"
