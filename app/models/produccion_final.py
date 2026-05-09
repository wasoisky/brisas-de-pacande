from app import db

class ProduccionFinal(db.Model):
    __tablename__ = 'produccion_final'

    id_produccion = db.Column(db.Integer, db.ForeignKey('produccion.id_produccion'), primary_key=True)
    id_producto = db.Column(db.Integer, db.ForeignKey('productos.id_producto'), primary_key=True)
    cantidad_producida = db.Column(db.Integer, nullable=False)