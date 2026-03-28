"""
Modelos de la base de datos
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Estudiante(db.Model):
    """Modelo para los estudiantes"""
    __tablename__ = 'estudiantes'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    apellido = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relación con notas
    notas = db.relationship('Nota', backref='estudiante', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Estudiante {self.nombre} {self.apellido}>'
    
    def to_dict(self):
        """Convierte el objeto a diccionario"""
        return {
            'id': self.id,
            'nombre': self.nombre,
            'apellido': self.apellido,
            'nombre_completo': f'{self.nombre} {self.apellido}',
            'email': self.email,
            'fecha_registro': self.fecha_registro.strftime('%Y-%m-%d'),
            'promedio': self.calcular_promedio()
        }
    
    def calcular_promedio(self):
        """Calcula el promedio general del estudiante"""
        if not self.notas:
            return 0.0
        total = sum(nota.valor for nota in self.notas)
        return round(total / len(self.notas), 2)


class Asignatura(db.Model):
    """Modelo para las asignaturas"""
    __tablename__ = 'asignaturas'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False, unique=True)
    descripcion = db.Column(db.Text)
    creditos = db.Column(db.Integer, default=3)
    
    # Relación con notas
    notas = db.relationship('Nota', backref='asignatura', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Asignatura {self.nombre}>'
    
    def to_dict(self):
        """Convierte el objeto a diccionario"""
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'creditos': self.creditos,
            'promedio': self.calcular_promedio(),
            'total_estudiantes': len(set(nota.estudiante_id for nota in self.notas))
        }
    
    def calcular_promedio(self):
        """Calcula el promedio de la asignatura"""
        if not self.notas:
            return 0.0
        total = sum(nota.valor for nota in self.notas)
        return round(total / len(self.notas), 2)


class Nota(db.Model):
    """Modelo para las notas"""
    __tablename__ = 'notas'
    
    id = db.Column(db.Integer, primary_key=True)
    valor = db.Column(db.Float, nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    observaciones = db.Column(db.Text)
    
    # Claves foráneas
    estudiante_id = db.Column(db.Integer, db.ForeignKey('estudiantes.id'), nullable=False)
    asignatura_id = db.Column(db.Integer, db.ForeignKey('asignaturas.id'), nullable=False)
    
    def __repr__(self):
        return f'<Nota {self.valor} - Estudiante {self.estudiante_id}>'
    
    def to_dict(self):
        """Convierte el objeto a diccionario"""
        return {
            'id': self.id,
            'valor': self.valor,
            'fecha': self.fecha.strftime('%Y-%m-%d'),
            'observaciones': self.observaciones,
            'estudiante_id': self.estudiante_id,
            'estudiante_nombre': f'{self.estudiante.nombre} {self.estudiante.apellido}',
            'asignatura_id': self.asignatura_id,
            'asignatura_nombre': self.asignatura.nombre,
            'estado': self.obtener_estado()
        }
    
    def obtener_estado(self):
        """Obtiene el estado de la nota (Aprobado/Reprobado)"""
        return 'Aprobado' if self.valor >= 6.0 else 'Reprobado'