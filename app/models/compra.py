from app import db
from datetime import datetime

class Compra(db.Model):
    __tablename__ = 'compras'

    id_compra = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_proveedor = db.Column(db.Integer, db.ForeignKey('proveedores.id_proveedor'), nullable=False)
    id_empleado = db.Column(db.Integer, db.ForeignKey('empleados.id_empleado'), nullable=False)
    fecha_hora = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    total_compra = db.Column(db.Numeric(12, 2), nullable=False, default=0.00)

    # Relación para acceder a los detalles fácilmente
    detalles = db.relationship('DetalleCompra', backref='compra', lazy=True)