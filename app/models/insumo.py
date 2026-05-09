from app import db

class Insumo(db.Model):
    __tablename__ = 'insumos'

    id_insumo = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre = db.Column(db.String(150), nullable=False)
    unidad_medida = db.Column(db.String(50), nullable=False) # Ej: Unidades, Metros, Kg
    stock_disponible = db.Column(db.Integer, nullable=False, default=0)

    def __repr__(self):
        return f'<Insumo {self.nombre}>'