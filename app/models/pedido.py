from app import db
from datetime import datetime

class Pedido(db.Model):
    __tablename__ = 'pedidos'

    id_pedido = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_cliente = db.Column(db.Integer, db.ForeignKey('clientes.id_cliente'), nullable=False)
    id_empleado = db.Column(db.Integer, db.ForeignKey('empleados.id_empleado'), nullable=False)
    fecha_hora = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    total_pedido = db.Column(db.Numeric(12, 2), nullable=False, default=0.00)
    estado = db.Column(db.String(30), nullable=False, default='PENDIENTE')

    # Relación para acceder fácilmente a los detalles
    detalles = db.relationship('DetallePedido', backref='pedido', lazy=True)