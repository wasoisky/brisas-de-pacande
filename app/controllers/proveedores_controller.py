from flask import Blueprint, request, jsonify
from app.models.proveedor import Proveedor
from app import db

# Definimos el Blueprint para proveedores
proveedores_bp = Blueprint('proveedores', __name__, url_prefix='/api/proveedores')

# --- 1. LISTAR TODOS LOS PROVEEDORES (GET) ---
@proveedores_bp.route('/', methods=['GET'])
def get_proveedores():
    """
    Listar todos los proveedores registrados
    ---
    tags:
      - Proveedores
    responses:
      200:
        description: Lista de proveedores obtenida exitosamente
        schema:
          type: array
          items:
            properties:
              id_proveedor: {type: integer, example: 1}
              nombre_empresa: {type: string, example: "Plásticos El Envase S.A."}
              contacto: {type: string, example: "María Gómez"}
              telefono: {type: string, example: "3109998877"}
    """
    try:
        proveedores = Proveedor.query.all()
        resultado = []
        for p in proveedores:
            resultado.append({
                "id_proveedor": p.id_proveedor,
                "nombre_empresa": p.nombre_empresa,
                "contacto": p.contacto,
                "telefono": p.telefono
            })
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 2. OBTENER UN PROVEEDOR POR ID (GET) ---
@proveedores_bp.route('/<int:id_proveedor>', methods=['GET'])
def get_proveedor(id_proveedor):
    """
    Buscar un proveedor específico por su ID
    ---
    tags:
      - Proveedores
    parameters:
      - in: path
        name: id_proveedor
        type: integer
        required: true
        description: ID del proveedor a consultar
    responses:
      200:
        description: Datos del proveedor encontrados
        schema:
          properties:
            id_proveedor: {type: integer}
            nombre_empresa: {type: string}
            contacto: {type: string}
            telefono: {type: string}
      404:
        description: Proveedor no encontrado
    """
    try:
        proveedor = db.session.get(Proveedor, id_proveedor)
        if not proveedor:
            return jsonify({"error": "Proveedor no encontrado"}), 404
            
        return jsonify({
            "id_proveedor": proveedor.id_proveedor,
            "nombre_empresa": proveedor.nombre_empresa,
            "contacto": proveedor.contacto,
            "telefono": proveedor.telefono
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 3. REGISTRAR UN NUEVO PROVEEDOR (POST) ---
@proveedores_bp.route('/', methods=['POST'])
def create_proveedor():
    """
    Registrar un nuevo proveedor en el sistema
    ---
    tags:
      - Proveedores
    parameters:
      - in: body
        name: body
        description: Datos de la empresa proveedora
        schema:
          type: object
          required:
            - nombre_empresa
          properties:
            nombre_empresa:
              type: string
              example: "Distribuidora de Tapas Melgar"
            contacto:
              type: string
              example: "Carlos Rodríguez"
            telefono:
              type: string
              example: "3158887766"
    responses:
      201:
        description: Proveedor registrado correctamente
        schema:
          properties:
            mensaje: {type: string}
            id_proveedor: {type: integer}
      400:
        description: El nombre de la empresa es obligatorio
    """
    try:
        data = request.get_json()
        
        if not data.get('nombre_empresa'):
            return jsonify({"error": "El nombre de la empresa es obligatorio"}), 400

        nuevo_proveedor = Proveedor(
            nombre_empresa=data['nombre_empresa'],
            contacto=data.get('contacto', ''),
            telefono=data.get('telefono', '')
        )
        db.session.add(nuevo_proveedor)
        db.session.commit()
        
        return jsonify({
            "mensaje": "Proveedor creado correctamente", 
            "id_proveedor": nuevo_proveedor.id_proveedor
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# --- 4. ACTUALIZAR UN PROVEEDOR (PUT) ---
@proveedores_bp.route('/<int:id_proveedor>', methods=['PUT'])
def update_proveedor(id_proveedor):
    """
    Actualizar datos de un proveedor existente
    ---
    tags:
      - Proveedores
    parameters:
      - in: path
        name: id_proveedor
        type: integer
        required: true
      - in: body
        name: body
        schema:
          type: object
          properties:
            nombre_empresa: {type: string, example: "Plásticos Globales SAS"}
            contacto: {type: string, example: "Juan Pérez"}
            telefono: {type: string, example: "3201112233"}
    responses:
      200:
        description: Proveedor actualizado con éxito
      404:
        description: Proveedor no encontrado
    """
    try:
        proveedor = db.session.get(Proveedor, id_proveedor)
        if not proveedor:
            return jsonify({"error": "Proveedor no encontrado"}), 404

        data = request.get_json()
        
        proveedor.nombre_empresa = data.get('nombre_empresa', proveedor.nombre_empresa)
        proveedor.contacto = data.get('contacto', proveedor.contacto)
        proveedor.telefono = data.get('telefono', proveedor.telefono)

        db.session.commit()
        return jsonify({"mensaje": "Proveedor actualizado correctamente"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# --- 5. ELIMINAR UN PROVEEDOR (DELETE) ---
@proveedores_bp.route('/<int:id_proveedor>', methods=['DELETE'])
def delete_proveedor(id_proveedor):
    """
    Eliminar un proveedor del sistema
    ---
    tags:
      - Proveedores
    parameters:
      - in: path
        name: id_proveedor
        type: integer
        required: true
    responses:
      200:
        description: Proveedor eliminado correctamente
      400:
        description: No se puede eliminar (El proveedor tiene historial de compras)
      404:
        description: Proveedor no encontrado
    """
    try:
        proveedor = db.session.get(Proveedor, id_proveedor)
        if not proveedor:
            return jsonify({"error": "Proveedor no encontrado"}), 404

        db.session.delete(proveedor)
        db.session.commit()
        return jsonify({"mensaje": "Proveedor eliminado correctamente"}), 200
    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "No se puede eliminar el proveedor. Existen registros de compras vinculados a esta entidad."
        }), 400