import os
from flask import Flask, send_from_directory
from .extensions import db, migrate, login_manager
from .config import Config


def create_app(config_class=None):
    app = Flask(__name__, static_folder='static', template_folder='templates')
    app.config.from_object(config_class or Config)

    # ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    # user loader
    from .models import Usuario
    @login_manager.user_loader
    def load_user(user_id):
        return Usuario.query.get(int(user_id))

    # serve uploads in development
    @app.route('/uploads/<path:filename>')
    def uploads(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    # blueprints
    from .blueprints.auth.routes import auth_bp
    from .blueprints.alumnos.routes import alumnos_bp
    from .blueprints.categorias.routes import categorias_bp
    from .blueprints.aranceles.routes import aranceles_bp
    from .blueprints.pagos.routes import pagos_bp
    from .blueprints.reportes.routes import reportes_bp
    from .blueprints.main.routes import main_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(alumnos_bp, url_prefix='/alumnos')
    app.register_blueprint(categorias_bp, url_prefix='/categorias')
    app.register_blueprint(aranceles_bp, url_prefix='/aranceles')
    app.register_blueprint(pagos_bp, url_prefix='/pagos')
    app.register_blueprint(reportes_bp, url_prefix='/reportes')
    app.register_blueprint(main_bp, url_prefix='')

    # shell_context
    from .models import Usuario, Categoria, Tutor, Alumno

    @app.shell_context_processor
    def make_context():
        return {'db': db, 'Usuario': Usuario, 'Categoria': Categoria, 'Alumno': Alumno, 'Tutor': Tutor}

    return app
