"""
Rutas para gestión de estudiantes
"""
from flask import request, jsonify
from models import db, Student
from routes import students_bp


@students_bp.route('', methods=['GET'])
def get_all_students():
    """Obtiene todos los estudiantes"""
    students = Student.query.order_by(Student.last_name).all()
    return jsonify({
        'success': True,
        'data': [student.to_dict() for student in students],
        'count': len(students)
    })


@students_bp.route('/<int:student_id>', methods=['GET'])
def get_student(student_id):
    """Obtiene un estudiante por ID"""
    student = Student.query.get_or_404(student_id)
    return jsonify({
        'success': True,
        'data': student.to_dict()
    })


@students_bp.route('', methods=['POST'])
def create_student():
    """Crea un nuevo estudiante"""
    data = request.get_json()
    
    # Validaciones
    if not data.get('first_name') or not data.get('last_name') or not data.get('email'):
        return jsonify({
            'success': False,
            'message': 'Nombre, apellido y email son requeridos'
        }), 400
    
    # Verificar email único
    if Student.query.filter_by(email=data['email']).first():
        return jsonify({
            'success': False,
            'message': 'El email ya está registrado'
        }), 400
    
    student = Student(
        first_name=data['first_name'].strip(),
        last_name=data['last_name'].strip(),
        email=data['email'].strip().lower()
    )
    
    db.session.add(student)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Estudiante creado exitosamente',
        'data': student.to_dict()
    }), 201


@students_bp.route('/<int:student_id>', methods=['PUT'])
def update_student(student_id):
    """Actualiza un estudiante"""
    student = Student.query.get_or_404(student_id)
    data = request.get_json()
    
    # Verificar email único si cambió
    if data.get('email') and data['email'] != student.email:
        if Student.query.filter_by(email=data['email']).first():
            return jsonify({
                'success': False,
                'message': 'El email ya está registrado'
            }), 400
    
    student.first_name = data.get('first_name', student.first_name).strip()
    student.last_name = data.get('last_name', student.last_name).strip()
    student.email = data.get('email', student.email).strip().lower()
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Estudiante actualizado exitosamente',
        'data': student.to_dict()
    })


@students_bp.route('/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    """Elimina un estudiante"""
    student = Student.query.get_or_404(student_id)
    
    db.session.delete(student)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Estudiante eliminado exitosamente'
    })


@students_bp.route('/<int:student_id>/grades', methods=['GET'])
def get_student_grades(student_id):
    """Obtiene las notas de un estudiante"""
    student = Student.query.get_or_404(student_id)
    
    return jsonify({
        'success': True,
        'data': {
            'student': student.to_dict(),
            'grades': [grade.to_dict() for grade in student.grades]
        }
    })