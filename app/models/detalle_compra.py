from app import db

class DetalleCompra(db.Model):
    __tablename__ = 'detalle_compra'

    id_compra = db.Column(db.Integer, db.ForeignKey('compras.id_compra'), primary_key=True)
    id_insumo = db.Column(db.Integer, db.ForeignKey('insumos.id_insumo'), primary_key=True)
    cantidad = db.Column(db.Integer, nullable=False)
    costo_unitario = db.Column(db.Numeric(12, 2), nullable=False)
    subtotal = db.Column(db.Numeric(12, 2), nullable=False)