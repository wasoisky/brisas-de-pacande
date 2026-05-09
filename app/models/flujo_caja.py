from app import db
from datetime import datetime

class FlujoCaja(db.Model):
    __tablename__ = 'flujo_caja'

    id_movimiento = db.Column(db.Integer, primary_key=True, autoincrement=True)
    fecha_hora = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    tipo_movimiento = db.Column(db.String(20), nullable=False) # 'INGRESO' o 'EGRESO'
    concepto = db.Column(db.String(250), nullable=False)
    monto = db.Column(db.Numeric(12, 2), nullable=False)
    id_pedido = db.Column(db.Integer, db.ForeignKey('pedidos.id_pedido'), nullable=True)
    id_empleado = db.Column(db.Integer, db.ForeignKey('empleados.id_empleado'), nullable=True)