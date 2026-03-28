"""
Rutas para gestión de notas
"""
from flask import request, jsonify
from models import db, Grade, Student, Subject
from routes import grades_bp


@grades_bp.route('', methods=['GET'])
def get_all_grades():
    """Obtiene todas las notas"""
    grades = Grade.query.order_by(Grade.date.desc()).all()
    return jsonify({
        'success': True,
        'data': [grade.to_dict() for grade in grades],
        'count': len(grades)
    })


@grades_bp.route('/<int:grade_id>', methods=['GET'])
def get_grade(grade_id):
    """Obtiene una nota por ID"""
    grade = Grade.query.get_or_404(grade_id)
    return jsonify({
        'success': True,
        'data': grade.to_dict()
    })


@grades_bp.route('', methods=['POST'])
def create_grade():
    """Crea una nueva nota"""
    data = request.get_json()
    
    # Validaciones
    if not data.get('value') or not data.get('student_id') or not data.get('subject_id'):
        return jsonify({
            'success': False,
            'message': 'Valor, estudiante y asignatura son requeridos'
        }), 400
    
    # Validar rango de nota
    value = float(data['value'])
    if value < 0 or value > 10:
        return jsonify({
            'success': False,
            'message': 'La nota debe estar entre 0 y 10'
        }), 400
    
    # Verificar que existan estudiante y asignatura
    student = Student.query.get(data['student_id'])
    subject = Subject.query.get(data['subject_id'])
    
    if not student:
        return jsonify({
            'success': False,
            'message': 'Estudiante no encontrado'
        }), 404
    
    if not subject:
        return jsonify({
            'success': False,
            'message': 'Asignatura no encontrada'
        }), 404
    
    grade = Grade(
        value=value,
        description=data.get('description', '').strip(),
        student_id=data['student_id'],
        subject_id=data['subject_id']
    )
    
    db.session.add(grade)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Nota registrada exitosamente',
        'data': grade.to_dict()
    }), 201


@grades_bp.route('/<int:grade_id>', methods=['PUT'])
def update_grade(grade_id):
    """Actualiza una nota"""
    grade = Grade.query.get_or_404(grade_id)
    data = request.get_json()
    
    # Validar rango de nota si se proporciona
    if data.get('value'):
        value = float(data['value'])
        if value < 0 or value > 10:
            return jsonify({
                'success': False,
                'message': 'La nota debe estar entre 0 y 10'
            }), 400
        grade.value = value
    
    grade.description = data.get('description', grade.description)
    
    if data.get('student_id'):
        student = Student.query.get(data['student_id'])
        if not student:
            return jsonify({
                'success': False,
                'message': 'Estudiante no encontrado'
            }), 404
        grade.student_id = data['student_id']
    
    if data.get('subject_id'):
        subject = Subject.query.get(data['subject_id'])
        if not subject:
            return jsonify({
                'success': False,
                'message': 'Asignatura no encontrada'
            }), 404
        grade.subject_id = data['subject_id']
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Nota actualizada exitosamente',
        'data': grade.to_dict()
    })


@grades_bp.route('/<int:grade_id>', methods=['DELETE'])
def delete_grade(grade_id):
    """Elimina una nota"""
    grade = Grade.query.get_or_404(grade_id)
    
    db.session.delete(grade)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Nota eliminada exitosamente'
    })


@grades_bp.route('/statistics', methods=['GET'])
def get_statistics():
    """Obtiene estadísticas generales"""
    students = Student.query.all()
    subjects = Subject.query.all()
    grades = Grade.query.all()
    
    # Calcular promedios
    general_average = 0
    if grades:
        general_average = round(sum(g.value for g in grades) / len(grades), 2)
    
    # Top estudiantes
    top_students = sorted(students, key=lambda s: s.get_average(), reverse=True)[:5]
    
    # Estadísticas por asignatura
    subject_stats = [
        {
            'name': subject.name,
            'average': subject.get_average(),
            'students_count': subject.to_dict()['students_count']
        }
        for subject in subjects
    ]
    
    return jsonify({
        'success': True,
        'data': {
            'total_students': len(students),
            'total_subjects': len(subjects),
            'total_grades': len(grades),
            'general_average': general_average,
            'top_students': [
                {'name': s.to_dict()['full_name'], 'average': s.get_average()}
                for s in top_students
            ],
            'subject_stats': subject_stats
        }
    })