"""
Aplicación principal del Sistema de Notas
"""
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from config import Config
from models import db, Estudiante, Asignatura, Nota


def create_app():
    """Factory de la aplicación Flask"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Inicializar extensiones
    db.init_app(app)
    
    # Crear tablas
    with app.app_context():
        db.create_all()
    
    return app


app = create_app()


# ==================== RUTAS DE PÁGINAS ====================

@app.route('/')
def index():
    """Página principal - Dashboard"""
    estudiantes = Estudiante.query.all()
    asignaturas = Asignatura.query.all()
    notas = Nota.query.all()
    
    # Estadísticas
    total_estudiantes = len(estudiantes)
    total_asignaturas = len(asignaturas)
    total_notas = len(notas)
    promedio_general = round(sum(n.valor for n in notas) / len(notas), 2) if notas else 0
    
    # Mejores estudiantes
    mejores_estudiantes = sorted(estudiantes, key=lambda e: e.calcular_promedio(), reverse=True)[:5]
    
    return render_template('index.html',
                          total_estudiantes=total_estudiantes,
                          total_asignaturas=total_asignaturas,
                          total_notas=total_notas,
                          promedio_general=promedio_general,
                          mejores_estudiantes=mejores_estudiantes,
                          asignaturas=asignaturas)


@app.route('/estudiantes')
def estudiantes_page():
    """Página de gestión de estudiantes"""
    estudiantes = Estudiante.query.order_by(Estudiante.apellido).all()
    return render_template('estudiantes.html', estudiantes=estudiantes)


@app.route('/asignaturas')
def asignaturas_page():
    """Página de gestión de asignaturas"""
    asignaturas = Asignatura.query.order_by(Asignatura.nombre).all()
    return render_template('asignaturas.html', asignaturas=asignaturas)


@app.route('/notas')
def notas_page():
    """Página de gestión de notas"""
    notas = Nota.query.order_by(Nota.fecha.desc()).all()
    estudiantes = Estudiante.query.order_by(Estudiante.apellido).all()
    asignaturas = Asignatura.query.order_by(Asignatura.nombre).all()
    return render_template('notas.html', 
                          notas=notas, 
                          estudiantes=estudiantes, 
                          asignaturas=asignaturas)


# ==================== API ESTUDIANTES ====================

@app.route('/api/estudiantes', methods=['GET'])
def obtener_estudiantes():
    """Obtiene todos los estudiantes"""
    estudiantes = Estudiante.query.all()
    return jsonify([e.to_dict() for e in estudiantes])


@app.route('/api/estudiantes', methods=['POST'])
def crear_estudiante():
    """Crea un nuevo estudiante"""
    data = request.json
    
    # Validaciones
    if not data.get('nombre') or not data.get('apellido') or not data.get('email'):
        return jsonify({'error': 'Todos los campos son requeridos'}), 400
    
    # Verificar email único
    if Estudiante.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'El email ya está registrado'}), 400
    
    estudiante = Estudiante(
        nombre=data['nombre'].strip(),
        apellido=data['apellido'].strip(),
        email=data['email'].strip().lower()
    )
    
    db.session.add(estudiante)
    db.session.commit()
    
    return jsonify(estudiante.to_dict()), 201


@app.route('/api/estudiantes/<int:id>', methods=['GET'])
def obtener_estudiante(id):
    """Obtiene un estudiante específico"""
    estudiante = Estudiante.query.get_or_404(id)
    data = estudiante.to_dict()
    data['notas'] = [n.to_dict() for n in estudiante.notas]
    return jsonify(data)


@app.route('/api/estudiantes/<int:id>', methods=['PUT'])
def actualizar_estudiante(id):
    """Actualiza un estudiante"""
    estudiante = Estudiante.query.get_or_404(id)
    data = request.json
    
    if data.get('nombre'):
        estudiante.nombre = data['nombre'].strip()
    if data.get('apellido'):
        estudiante.apellido = data['apellido'].strip()
    if data.get('email'):
        # Verificar que el email no pertenezca a otro estudiante
        existente = Estudiante.query.filter_by(email=data['email']).first()
        if existente and existente.id != id:
            return jsonify({'error': 'El email ya está registrado'}), 400
        estudiante.email = data['email'].strip().lower()
    
    db.session.commit()
    return jsonify(estudiante.to_dict())


@app.route('/api/estudiantes/<int:id>', methods=['DELETE'])
def eliminar_estudiante(id):
    """Elimina un estudiante"""
    estudiante = Estudiante.query.get_or_404(id)
    db.session.delete(estudiante)
    db.session.commit()
    return jsonify({'mensaje': 'Estudiante eliminado correctamente'})


# ==================== API ASIGNATURAS ====================

@app.route('/api/asignaturas', methods=['GET'])
def obtener_asignaturas():
    """Obtiene todas las asignaturas"""
    asignaturas = Asignatura.query.all()
    return jsonify([a.to_dict() for a in asignaturas])


@app.route('/api/asignaturas', methods=['POST'])
def crear_asignatura():
    """Crea una nueva asignatura"""
    data = request.json
    
    if not data.get('nombre'):
        return jsonify({'error': 'El nombre es requerido'}), 400
    
    if Asignatura.query.filter_by(nombre=data['nombre']).first():
        return jsonify({'error': 'La asignatura ya existe'}), 400
    
    asignatura = Asignatura(
        nombre=data['nombre'].strip(),
        descripcion=data.get('descripcion', '').strip(),
        creditos=data.get('creditos', 3)
    )
    
    db.session.add(asignatura)
    db.session.commit()
    
    return jsonify(asignatura.to_dict()), 201


@app.route('/api/asignaturas/<int:id>', methods=['GET'])
def obtener_asignatura(id):
    """Obtiene una asignatura específica"""
    asignatura = Asignatura.query.get_or_404(id)
    data = asignatura.to_dict()
    data['notas'] = [n.to_dict() for n in asignatura.notas]
    return jsonify(data)


@app.route('/api/asignaturas/<int:id>', methods=['PUT'])
def actualizar_asignatura(id):
    """Actualiza una asignatura"""
    asignatura = Asignatura.query.get_or_404(id)
    data = request.json
    
    if data.get('nombre'):
        existente = Asignatura.query.filter_by(nombre=data['nombre']).first()
        if existente and existente.id != id:
            return jsonify({'error': 'La asignatura ya existe'}), 400
        asignatura.nombre = data['nombre'].strip()
    if data.get('descripcion') is not None:
        asignatura.descripcion = data['descripcion'].strip()
    if data.get('creditos'):
        asignatura.creditos = data['creditos']
    
    db.session.commit()
    return jsonify(asignatura.to_dict())


@app.route('/api/asignaturas/<int:id>', methods=['DELETE'])
def eliminar_asignatura(id):
    """Elimina una asignatura"""
    asignatura = Asignatura.query.get_or_404(id)
    db.session.delete(asignatura)
    db.session.commit()
    return jsonify({'mensaje': 'Asignatura eliminada correctamente'})


# ==================== API NOTAS ====================

@app.route('/api/notas', methods=['GET'])
def obtener_notas():
    """Obtiene todas las notas"""
    notas = Nota.query.all()
    return jsonify([n.to_dict() for n in notas])


@app.route('/api/notas', methods=['POST'])
def crear_nota():
    """Crea una nueva nota"""
    data = request.json
    
    # Validaciones
    if not all([data.get('valor'), data.get('estudiante_id'), data.get('asignatura_id')]):
        return jsonify({'error': 'Todos los campos son requeridos'}), 400
    
    valor = float(data['valor'])
    if valor < 0 or valor > 10:
        return jsonify({'error': 'La nota debe estar entre 0 y 10'}), 400
    
    # Verificar que existan el estudiante y la asignatura
    if not Estudiante.query.get(data['estudiante_id']):
        return jsonify({'error': 'Estudiante no encontrado'}), 404
    if not Asignatura.query.get(data['asignatura_id']):
        return jsonify({'error': 'Asignatura no encontrada'}), 404
    
    nota = Nota(
        valor=valor,
        observaciones=data.get('observaciones', '').strip(),
        estudiante_id=data['estudiante_id'],
        asignatura_id=data['asignatura_id']
    )
    
    db.session.add(nota)
    db.session.commit()
    
    return jsonify(nota.to_dict()), 201


@app.route('/api/notas/<int:id>', methods=['PUT'])
def actualizar_nota(id):
    """Actualiza una nota"""
    nota = Nota.query.get_or_404(id)
    data = request.json
    
    if data.get('valor'):
        valor = float(data['valor'])
        if valor < 0 or valor > 10:
            return jsonify({'error': 'La nota debe estar entre 0 y 10'}), 400
        nota.valor = valor
    if data.get('observaciones') is not None:
        nota.observaciones = data['observaciones'].strip()
    if data.get('estudiante_id'):
        if not Estudiante.query.get(data['estudiante_id']):
            return jsonify({'error': 'Estudiante no encontrado'}), 404
        nota.estudiante_id = data['estudiante_id']
    if data.get('asignatura_id'):
        if not Asignatura.query.get(data['asignatura_id']):
            return jsonify({'error': 'Asignatura no encontrada'}), 404
        nota.asignatura_id = data['asignatura_id']
    
    db.session.commit()
    return jsonify(nota.to_dict())


@app.route('/api/notas/<int:id>', methods=['DELETE'])
def eliminar_nota(id):
    """Elimina una nota"""
    nota = Nota.query.get_or_404(id)
    db.session.delete(nota)
    db.session.commit()
    return jsonify({'mensaje': 'Nota eliminada correctamente'})


# ==================== API ESTADÍSTICAS ====================

@app.route('/api/estadisticas')
def obtener_estadisticas():
    """Obtiene estadísticas generales"""
    estudiantes = Estudiante.query.all()
    asignaturas = Asignatura.query.all()
    notas = Nota.query.all()
    
    return jsonify({
        'total_estudiantes': len(estudiantes),
        'total_asignaturas': len(asignaturas),
        'total_notas': len(notas),
        'promedio_general': round(sum(n.valor for n in notas) / len(notas), 2) if notas else 0,
        'aprobados': len([n for n in notas if n.valor >= 6.0]),
        'reprobados': len([n for n in notas if n.valor < 6.0])
    })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)