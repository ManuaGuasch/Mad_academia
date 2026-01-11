"""initial

Revision ID: 0001
Revises: 
Create Date: 2026-01-10 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('usuario',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('username', sa.String(80), nullable=False, unique=True),
        sa.Column('password_hash', sa.String(128), nullable=False),
        sa.Column('rol', sa.String(20), nullable=True),
    )
    op.create_table('categoria',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('anio', sa.Integer, nullable=False),
        sa.Column('nombre', sa.String(80)),
    )
    op.create_table('tutor',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('nombre', sa.String(150), nullable=False),
        sa.Column('ci', sa.String(20), unique=True),
        sa.Column('telefono', sa.String(50)),
        sa.Column('direccion', sa.String(200)),
    )
    op.create_table('alumno',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('nombre', sa.String(150), nullable=False),
        sa.Column('ci', sa.String(20), unique=True),
        sa.Column('fecha_nac', sa.Date),
        sa.Column('categoria_id', sa.Integer, sa.ForeignKey('categoria.id')),
        sa.Column('tutor_id', sa.Integer, sa.ForeignKey('tutor.id')),
        sa.Column('estado', sa.String(20)),
    )
    op.create_table('documento_tipo',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('nombre', sa.String(120), nullable=False),
    )
    op.create_table('documento_alumno',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('alumno_id', sa.Integer, sa.ForeignKey('alumno.id')),
        sa.Column('documento_tipo_id', sa.Integer, sa.ForeignKey('documento_tipo.id')),
        sa.Column('archivo', sa.String(200)),
        sa.Column('estado', sa.String(20)),
        sa.Column('fecha_carga', sa.DateTime),
        sa.Column('vence_el', sa.Date),
    )
    op.create_table('temporada',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('anio', sa.Integer, nullable=False),
        sa.Column('activa', sa.Boolean, default=False),
    )
    op.create_table('arancel',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('temporada_id', sa.Integer, sa.ForeignKey('temporada.id')),
        sa.Column('categoria_id', sa.Integer, sa.ForeignKey('categoria.id')),
        sa.Column('tipo', sa.String(20)),
        sa.Column('monto', sa.Float),
    )
    op.create_table('cuota_mensual',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('alumno_id', sa.Integer, sa.ForeignKey('alumno.id')),
        sa.Column('temporada_id', sa.Integer, sa.ForeignKey('temporada.id')),
        sa.Column('mes', sa.Integer),
        sa.Column('monto', sa.Float),
        sa.Column('estado', sa.String(20)),
        sa.Column('fecha_venc', sa.Date),
    )
    op.create_table('pago',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('alumno_id', sa.Integer, sa.ForeignKey('alumno.id')),
        sa.Column('temporada_id', sa.Integer, sa.ForeignKey('temporada.id')),
        sa.Column('fecha', sa.DateTime),
        sa.Column('total', sa.Float),
        sa.Column('metodo', sa.String(50)),
        sa.Column('referencia', sa.String(150)),
        sa.Column('observacion', sa.String(250)),
    )
    op.create_table('pago_detalle',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('pago_id', sa.Integer, sa.ForeignKey('pago.id')),
        sa.Column('concepto', sa.String(50)),
        sa.Column('mes', sa.Integer, nullable=True),
        sa.Column('monto', sa.Float),
    )
    op.create_table('recibo',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('pago_id', sa.Integer, sa.ForeignKey('pago.id')),
        sa.Column('numero', sa.String(40), unique=True),
        sa.Column('fecha_emision', sa.DateTime),
        sa.Column('recibido_de', sa.String(200)),
        sa.Column('ci_ruc', sa.String(50)),
    )


def downgrade():
    op.drop_table('recibo')
    op.drop_table('pago_detalle')
    op.drop_table('pago')
    op.drop_table('cuota_mensual')
    op.drop_table('arancel')
    op.drop_table('temporada')
    op.drop_table('documento_alumno')
    op.drop_table('documento_tipo')
    op.drop_table('alumno')
    op.drop_table('tutor')
    op.drop_table('categoria')
    op.drop_table('usuario')
