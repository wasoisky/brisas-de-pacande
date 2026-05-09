from app import db
from datetime import datetime

class Auditoria(db.Model):
    __tablename__ = 'auditoria'

    id_auditoria = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_empleado = db.Column(db.Integer, db.ForeignKey('empleados.id_empleado'), nullable=False) # Quién hizo el ajuste
    fecha = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    tipo_item = db.Column(db.String(50), nullable=False) # 'PRODUCTO' o 'INSUMO'
    id_item = db.Column(db.Integer, nullable=False)
    valor_anterior = db.Column(db.Integer, nullable=False)
    valor_nuevo = db.Column(db.Integer, nullable=False)
    motivo = db.Column(db.String(250), nullable=False) # Ej: "Botellón roto en bodega"