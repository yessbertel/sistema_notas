"""
Inicialización de los blueprints de rutas
"""
from flask import Blueprint

# Crear blueprints
students_bp = Blueprint('students', __name__, url_prefix='/api/students')
subjects_bp = Blueprint('subjects', __name__, url_prefix='/api/subjects')
grades_bp = Blueprint('grades', __name__, url_prefix='/api/grades')

# Importar rutas
from routes import students, subjects, grades