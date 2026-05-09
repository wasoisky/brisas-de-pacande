from app import db
from datetime import datetime

class Produccion(db.Model):
    __tablename__ = 'produccion'

    id_produccion = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_empleado = db.Column(db.Integer, db.ForeignKey('empleados.id_empleado'), nullable=False)
    fecha_turno = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    observaciones = db.Column(db.Text, nullable=True)

    # Relaciones para acceder fácilmente a lo que se gastó y lo que se produjo
    consumos = db.relationship('ConsumoInsumo', backref='turno', lazy=True)
    produccion_final = db.relationship('ProduccionFinal', backref='turno', lazy=True)