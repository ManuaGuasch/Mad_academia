from flask import Blueprint
aranceles_bp = Blueprint('aranceles', __name__)
from . import routes
