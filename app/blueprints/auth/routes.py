from flask import Blueprint, render_template, redirect, url_for, flash, request
from werkzeug.urls import url_parse
from flask_login import login_user, logout_user, login_required, current_user
from ...extensions import db
from ...models import Usuario

auth_bp = Blueprint('auth', __name__, template_folder='templates')

@auth_bp.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        u = Usuario.query.filter_by(username=username).first()
        if u and u.check_password(password):
            login_user(u)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.index'))
        flash('Usuario o contraseña inválidos')
    return render_template('auth/login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
