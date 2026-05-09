from app import db

class Cliente(db.Model):
    __tablename__ = 'clientes'

    id_cliente = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre = db.Column(db.String(150), nullable=False)
    telefono = db.Column(db.String(20), nullable=True)
    direccion = db.Column(db.String(250), nullable=True)
    nit_cedula = db.Column(db.String(20), unique=True, nullable=True)

    def __repr__(self):
        return f'<Cliente {self.nombre}>'