"""
Rutas para gestión de asignaturas
"""
from flask import request, jsonify
from models import db, Subject
from routes import subjects_bp


@subjects_bp.route('', methods=['GET'])
def get_all_subjects():
    """Obtiene todas las asignaturas"""
    subjects = Subject.query.order_by(Subject.name).all()
    return jsonify({
        'success': True,
        'data': [subject.to_dict() for subject in subjects],
        'count': len(subjects)
    })


@subjects_bp.route('/<int:subject_id>', methods=['GET'])
def get_subject(subject_id):
    """Obtiene una asignatura por ID"""
    subject = Subject.query.get_or_404(subject_id)
    return jsonify({
        'success': True,
        'data': subject.to_dict()
    })


@subjects_bp.route('', methods=['POST'])
def create_subject():
    """Crea una nueva asignatura"""
    data = request.get_json()
    
    # Validaciones
    if not data.get('name') or not data.get('code'):
        return jsonify({
            'success': False,
            'message': 'Nombre y código son requeridos'
        }), 400
    
    # Verificar código único
    if Subject.query.filter_by(code=data['code']).first():
        return jsonify({
            'success': False,
            'message': 'El código ya está registrado'
        }), 400
    
    subject = Subject(
        name=data['name'].strip(),
        code=data['code'].strip().upper(),
        credits=data.get('credits', 3),
        description=data.get('description', '').strip()
    )
    
    db.session.add(subject)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Asignatura creada exitosamente',
        'data': subject.to_dict()
    }), 201


@subjects_bp.route('/<int:subject_id>', methods=['PUT'])
def update_subject(subject_id):
    """Actualiza una asignatura"""
    subject = Subject.query.get_or_404(subject_id)
    data = request.get_json()
    
    # Verificar código único si cambió
    if data.get('code') and data['code'] != subject.code:
        if Subject.query.filter_by(code=data['code']).first():
            return jsonify({
                'success': False,
                'message': 'El código ya está registrado'
            }), 400
    
    subject.name = data.get('name', subject.name).strip()
    subject.code = data.get('code', subject.code).strip().upper()
    subject.credits = data.get('credits', subject.credits)
    subject.description = data.get('description', subject.description)
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Asignatura actualizada exitosamente',
        'data': subject.to_dict()
    })


@subjects_bp.route('/<int:subject_id>', methods=['DELETE'])
def delete_subject(subject_id):
    """Elimina una asignatura"""
    subject = Subject.query.get_or_404(subject_id)
    
    db.session.delete(subject)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Asignatura eliminada exitosamente'
    })


@subjects_bp.route('/<int:subject_id>/grades', methods=['GET'])
def get_subject_grades(subject_id):
    """Obtiene las notas de una asignatura"""
    subject = Subject.query.get_or_404(subject_id)
    
    return jsonify({
        'success': True,
        'data': {
            'subject': subject.to_dict(),
            'grades': [grade.to_dict() for grade in subject.grades]
        }
    })