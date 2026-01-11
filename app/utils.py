from functools import wraps
from flask_login import current_user
from flask import flash, redirect, url_for


def require_role(role):
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Login requerido')
                return redirect(url_for('auth.login'))
            if current_user.rol != role:
                flash('No autorizado')
                return redirect(url_for('main.index'))
            return f(*args, **kwargs)
        return wrapped
    return decorator


def allowed_file(filename, allowed_ext):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_ext
