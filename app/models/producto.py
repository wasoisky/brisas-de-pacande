from app import db

class Producto(db.Model):
    __tablename__ = 'productos'

    id_producto = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre = db.Column(db.String(150), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    precio_venta_actual = db.Column(db.Numeric(12, 2), nullable=False)
    stock_disponible = db.Column(db.Integer, nullable=False, default=0)

    def __repr__(self):
        return f'<Producto {self.nombre}>'