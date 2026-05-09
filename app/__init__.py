from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flasgger import Swagger
from config import Config


# 1. Instanciar extensiones globalmente (vacías por ahora)
db = SQLAlchemy()
migrate = Migrate()
swagger = Swagger()

def create_app():
    # 2. Inicializar la app Flask
    app = Flask(__name__)
    
    # 3. Cargar la configuración
    app.config.from_object(Config)
    
    # 4. Vincular extensiones con la app
    db.init_app(app)
    migrate.init_app(app, db)
    swagger.init_app(app)
    
    # Ruta de prueba para verificar la conexión a la Base de Datos
    @app.route('/test-db')
    def test_db():
        try:
            # Intenta hacer una conexión rápida al motor de base de datos
            with db.engine.connect() as connection:
                return jsonify({"status": "success", "message": "¡Conexión a PostgreSQL exitosa!"})
        except Exception as e:
            return jsonify({"status": "error", "message": f"Error conectando a la BD: {str(e)}"}), 500
  
  
    # Importar los modelos justo antes de retornar la app
    from app import models
   
   
    # --- NUEVO: Registrar Blueprints ---
   
    from app.controllers.clientes_controller import clientes_bp
    from app.controllers.pedidos_controller import pedidos_bp
    from app.controllers.insumos_controller import insumos_bp
    from app.controllers.proveedores_controller import proveedores_bp
    from app.controllers.productos_controller import productos_bp # <--- Revisa estos
    from app.controllers.empleados_controller import empleados_bp #
    from app.controllers.produccion_controller import produccion_bp
    from app.controllers.compras_controller import compras_bp
    from app.controllers.auditoria_controller import auditoria_bp
    from app.controllers.detalles_pedidos_controller import detalles_pedidos_bp
    from app.controllers.detalles_compras_controller import detalles_compras_bp
    from app.controllers.consumo_insumos_controller import consumo_insumos_bp
    from app.controllers.produccion_final_controller import produccion_final_bp
    
    app.register_blueprint(clientes_bp)
    app.register_blueprint(pedidos_bp)
    app.register_blueprint(insumos_bp)
    app.register_blueprint(proveedores_bp)
    app.register_blueprint(productos_bp) # <--- Asegúrate de que estén aquí
    app.register_blueprint(empleados_bp)
    app.register_blueprint(produccion_bp)
    app.register_blueprint(compras_bp)
    app.register_blueprint(auditoria_bp)
    app.register_blueprint(detalles_pedidos_bp)
    app.register_blueprint(detalles_compras_bp)
    app.register_blueprint(consumo_insumos_bp)
    app.register_blueprint(produccion_final_bp)
    
    
    return app