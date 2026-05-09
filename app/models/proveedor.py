from app import db

class Proveedor(db.Model):
    __tablename__ = 'proveedores'

    id_proveedor = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre_empresa = db.Column(db.String(200), nullable=False)
    contacto = db.Column(db.String(150), nullable=True)
    telefono = db.Column(db.String(20), nullable=True)

    def __repr__(self):
        return f'<Proveedor {self.nombre_empresa}>'