from flask import Blueprint, request, jsonify
from app.models.insumo import Insumo
from app import db

# Definimos el Blueprint para insumos
insumos_bp = Blueprint('insumos', __name__, url_prefix='/api/insumos')

# --- 1. LISTAR TODOS LOS INSUMOS (GET) ---
@insumos_bp.route('/', methods=['GET'])
def get_insumos():
    """
    Listar inventario de materias primas
    ---
    tags:
      - Insumos
    responses:
      200:
        description: Lista de insumos obtenida exitosamente
        schema:
          type: array
          items:
            properties:
              id_insumo: {type: integer, example: 1}
              nombre: {type: string, example: "Tapa Azul 28mm"}
              unidad_medida: {type: string, example: "Unidades"}
              stock_disponible: {type: integer, example: 500}
    """
    try:
        insumos = Insumo.query.all()
        resultado = []
        for i in insumos:
            resultado.append({
                "id_insumo": i.id_insumo,
                "nombre": i.nombre,
                "unidad_medida": i.unidad_medida,
                "stock_disponible": i.stock_disponible
            })
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 2. OBTENER UN INSUMO POR ID (GET) ---
@insumos_bp.route('/<int:id_insumo>', methods=['GET'])
def get_insumo(id_insumo):
    """
    Consultar un insumo específico por su ID
    ---
    tags:
      - Insumos
    parameters:
      - in: path
        name: id_insumo
        type: integer
        required: true
        description: ID de la materia prima a consultar
    responses:
      200:
        description: Datos del insumo encontrados
        schema:
          properties:
            id_insumo: {type: integer}
            nombre: {type: string}
            unidad_medida: {type: string}
            stock_disponible: {type: integer}
      404:
        description: Insumo no encontrado
    """
    try:
        insumo = db.session.get(Insumo, id_insumo)
        if not insumo:
            return jsonify({"error": "Insumo no encontrado"}), 404
            
        return jsonify({
            "id_insumo": insumo.id_insumo,
            "nombre": insumo.nombre,
            "unidad_medida": insumo.unidad_medida,
            "stock_disponible": insumo.stock_disponible
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 3. CREAR UN NUEVO INSUMO (POST) ---
@insumos_bp.route('/', methods=['POST'])
def create_insumo():
    """
    Registrar un nuevo insumo (Materia Prima)
    ---
    tags:
      - Insumos
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required:
            - nombre
            - unidad_medida
          properties:
            nombre:
              type: string
              example: "Etiquetas Brisas 20L"
            unidad_medida:
              type: string
              example: "Unidades"
            stock_disponible:
              type: integer
              example: 0
    responses:
      201:
        description: Insumo registrado correctamente
        schema:
          properties:
            mensaje: {type: string}
            id_insumo: {type: integer}
      400:
        description: Datos obligatorios faltantes
    """
    try:
        data = request.get_json()
        
        if not data.get('nombre') or not data.get('unidad_medida'):
            return jsonify({"error": "El nombre y la unidad de medida son obligatorios"}), 400

        nuevo_insumo = Insumo(
            nombre=data['nombre'],
            unidad_medida=data['unidad_medida'],
            stock_disponible=data.get('stock_disponible', 0)
        )
        db.session.add(nuevo_insumo)
        db.session.commit()
        
        return jsonify({
            "mensaje": "Insumo creado correctamente", 
            "id_insumo": nuevo_insumo.id_insumo
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# --- 4. ACTUALIZAR UN INSUMO (PUT) ---
@insumos_bp.route('/<int:id_insumo>', methods=['PUT'])
def update_insumo(id_insumo):
    """
    Actualizar datos de un insumo existente
    ---
    tags:
      - Insumos
    parameters:
      - in: path
        name: id_insumo
        type: integer
        required: true
      - in: body
        name: body
        schema:
          type: object
          properties:
            nombre: {type: string, example: "Tapas Rojas 28mm"}
            unidad_medida: {type: string, example: "Millares"}
            stock_disponible: {type: integer, example: 500}
    responses:
      200:
        description: Insumo actualizado correctamente
      404:
        description: Insumo no encontrado
    """
    try:
        insumo = db.session.get(Insumo, id_insumo)
        if not insumo:
            return jsonify({"error": "Insumo no encontrado"}), 404

        data = request.get_json()
        
        insumo.nombre = data.get('nombre', insumo.nombre)
        insumo.unidad_medida = data.get('unidad_medida', insumo.unidad_medida)
        insumo.stock_disponible = data.get('stock_disponible', insumo.stock_disponible)

        db.session.commit()
        return jsonify({"mensaje": "Insumo actualizado correctamente"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# --- 5. ELIMINAR UN INSUMO (DELETE) ---
@insumos_bp.route('/<int:id_insumo>', methods=['DELETE'])
def delete_insumo(id_insumo):
    """
    Eliminar un insumo (Solo si no tiene historial operativo)
    ---
    tags:
      - Insumos
    parameters:
      - in: path
        name: id_insumo
        type: integer
        required: true
    responses:
      200:
        description: Insumo eliminado
      400:
        description: El insumo está vinculado a compras o producción
    """
    try:
        insumo = db.session.get(Insumo, id_insumo)
        if not insumo:
            return jsonify({"error": "Insumo no encontrado"}), 404

        db.session.delete(insumo)
        db.session.commit()
        return jsonify({"mensaje": "Insumo eliminado correctamente"}), 200
    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "No se puede eliminar el insumo. Está asociado a registros de compras o de producción."
        }), 400