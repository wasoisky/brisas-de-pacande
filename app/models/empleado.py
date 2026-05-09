from app import db
from datetime import datetime

class Empleado(db.Model):
    __tablename__ = 'empleados'

    id_empleado = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre = db.Column(db.String(150), nullable=False)
    cargo = db.Column(db.String(100), nullable=False)
    fecha_contratacion = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    salario = db.Column(db.Numeric(10, 2), nullable=False) 
    # SQLAlchemy usa Numeric para DECIMAL

    def __repr__(self):
        return f'<Empleado {self.nombre} - {self.cargo}>'