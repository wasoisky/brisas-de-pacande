from flask import Blueprint, request, jsonify
from app.models.producto import Producto
from app import db

productos_bp = Blueprint('productos', __name__, url_prefix='/api/productos')

# --- 1. LISTAR TODO (GET) ---
@productos_bp.route('/', methods=['GET'])
def get_productos():
    """
    Obtener inventario completo de productos terminados
    ---
    tags:
      - Productos
    responses:
      200:
        description: Lista de productos retornada con éxito
        schema:
          type: array
          items:
            properties:
              id_producto: {type: integer, example: 1}
              nombre: {type: string, example: "Botellón 20L"}
              precio: {type: number, example: 12000.0}
              stock: {type: integer, example: 150}
    """
    try:
        productos = Producto.query.all()
        return jsonify([{
            "id_producto": p.id_producto, 
            "nombre": p.nombre, 
            "precio": float(p.precio_venta_actual), 
            "stock": p.stock_disponible
        } for p in productos]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 2. BUSCAR POR ID (GET) ---
@productos_bp.route('/<int:id_producto>', methods=['GET'])
def get_producto(id_producto):
    """
    Consultar un producto específico por su ID
    ---
    tags:
      - Productos
    parameters:
      - in: path
        name: id_producto
        type: integer
        required: true
        description: ID del producto a consultar
    responses:
      200:
        description: Datos del producto encontrados
        schema:
          properties:
            id_producto: {type: integer}
            nombre: {type: string}
            precio: {type: number}
            stock: {type: integer}
      404:
        description: Producto no encontrado
    """
    p = db.session.get(Producto, id_producto)
    if not p: return jsonify({"error": "Producto no encontrado"}), 404
    return jsonify({
        "id_producto": p.id_producto, 
        "nombre": p.nombre, 
        "precio": float(p.precio_venta_actual), 
        "stock": p.stock_disponible
    }), 200

# --- 3. CREAR (POST) ---
@productos_bp.route('/', methods=['POST'])
def create_producto():
    """
    Registrar un nuevo producto en el catálogo
    ---
    tags:
      - Productos
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [nombre, precio_venta_actual]
          properties:
            nombre: {type: string, example: "Paca de Agua 600ml x 12"}
            precio_venta_actual: {type: number, example: 15000}
            stock_disponible: {type: integer, example: 0}
    responses:
      201:
        description: Producto creado exitosamente
      400:
        description: Faltan datos obligatorios
    """
    try:
        data = request.get_json()
        nuevo = Producto(
            nombre=data['nombre'], 
            precio_venta_actual=data['precio_venta_actual'], 
            stock_disponible=data.get('stock_disponible', 0)
        )
        db.session.add(nuevo)
        db.session.commit()
        return jsonify({"mensaje": "Producto creado", "id_producto": nuevo.id_producto}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# --- 4. ACTUALIZAR (PUT) ---
@productos_bp.route('/<int:id_producto>', methods=['PUT'])
def update_producto(id_producto):
    """
    Actualizar datos de un producto (Precio, nombre o stock manual)
    ---
    tags:
      - Productos
    parameters:
      - in: path
        name: id_producto
        type: integer
        required: true
      - in: body
        name: body
        schema:
          type: object
          properties:
            nombre: {type: string, example: "Botellón 20L - Premium"}
            precio_venta_actual: {type: number, example: 13000}
            stock_disponible: {type: integer}
    responses:
      200:
        description: Producto actualizado correctamente
      404:
        description: Producto no encontrado
    """
    try:
        p = db.session.get(Producto, id_producto)
        if not p: return jsonify({"error": "No encontrado"}), 404
        data = request.get_json()
        
        p.nombre = data.get('nombre', p.nombre)
        p.precio_venta_actual = data.get('precio_venta_actual', p.precio_venta_actual)
        p.stock_disponible = data.get('stock_disponible', p.stock_disponible)
        
        db.session.commit()
        return jsonify({"mensaje": "Producto actualizado correctamente"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# --- 5. ELIMINAR (DELETE) ---
@productos_bp.route('/<int:id_producto>', methods=['DELETE'])
def delete_producto(id_producto):
    """
    Eliminar un producto del sistema
    ---
    tags:
      - Productos
    parameters:
      - in: path
        name: id_producto
        type: integer
        required: true
    responses:
      200:
        description: Producto eliminado exitosamente
      400:
        description: No se puede eliminar por integridad referencial (Tiene ventas)
    """
    try:
        p = db.session.get(Producto, id_producto)
        if not p: return jsonify({"error": "No encontrado"}), 404
        db.session.delete(p)
        db.session.commit()
        return jsonify({"mensaje": "Producto eliminado"}), 200
    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "No se puede eliminar: este producto ya está vinculado a pedidos o producción."
        }), 400