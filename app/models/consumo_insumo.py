from app import db

class ConsumoInsumo(db.Model):
    __tablename__ = 'consumo_insumos'

    id_produccion = db.Column(db.Integer, db.ForeignKey('produccion.id_produccion'), primary_key=True)
    id_insumo = db.Column(db.Integer, db.ForeignKey('insumos.id_insumo'), primary_key=True)
    cantidad_utilizada = db.Column(db.Integer, nullable=False)