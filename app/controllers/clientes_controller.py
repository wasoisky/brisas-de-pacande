from flask import Blueprint, request, jsonify
from app.models.cliente import Cliente
from app import db

# Definimos el Blueprint para clientes
clientes_bp = Blueprint('clientes', __name__, url_prefix='/api/clientes')

# --- 1. LISTAR TODOS LOS CLIENTES (GET) ---
@clientes_bp.route('/', methods=['GET'])
def get_clientes():
    """
    Listar todos los clientes registrados
    ---
    tags:
      - Clientes
    responses:
      200:
        description: Lista de clientes obtenida exitosamente
        schema:
          type: array
          items:
            properties:
              id_cliente: {type: integer, example: 1}
              nombre: {type: string, example: "Supermercado El Éxito"}
              telefono: {type: string, example: "3112223344"}
              direccion: {type: string, example: "Calle Principal # 45, Melgar"}
              nit_cedula: {type: string, example: "900123456-7"}
    """
    try:
        clientes = Cliente.query.all()
        resultado = []
        for c in clientes:
            resultado.append({
                "id_cliente": c.id_cliente,
                "nombre": c.nombre,
                "telefono": c.telefono,
                "direccion": c.direccion,
                "nit_cedula": c.nit_cedula
            })
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 2. OBTENER UN CLIENTE POR ID (GET) ---
@clientes_bp.route('/<int:id_cliente>', methods=['GET'])
def get_cliente(id_cliente):
    """
    Buscar un cliente específico por su ID
    ---
    tags:
      - Clientes
    parameters:
      - in: path
        name: id_cliente
        type: integer
        required: true
        description: ID del cliente a consultar
    responses:
      200:
        description: Datos del cliente encontrados
        schema:
          properties:
            id_cliente: {type: integer}
            nombre: {type: string}
            telefono: {type: string}
            direccion: {type: string}
            nit_cedula: {type: string}
      404:
        description: Cliente no encontrado
    """
    try:
        cliente = db.session.get(Cliente, id_cliente)
        if not cliente:
            return jsonify({"error": "Cliente no encontrado"}), 404
            
        return jsonify({
            "id_cliente": cliente.id_cliente,
            "nombre": cliente.nombre,
            "telefono": cliente.telefono,
            "direccion": cliente.direccion,
            "nit_cedula": cliente.nit_cedula
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 3. CREAR UN NUEVO CLIENTE (POST) ---
@clientes_bp.route('/', methods=['POST'])
def create_cliente():
    """
    Registrar un nuevo cliente en el sistema
    ---
    tags:
      - Clientes
    parameters:
      - in: body
        name: body
        description: Datos del cliente a registrar
        schema:
          type: object
          required:
            - nombre
          properties:
            nombre:
              type: string
              example: Supermercado El Éxito
            telefono:
              type: string
              example: "3112223344"
            direccion:
              type: string
              example: Calle Principal # 45, Melgar
            nit_cedula:
              type: string
              example: "900123456-7"
    responses:
      201:
        description: Cliente creado exitosamente
        schema:
          properties:
            mensaje: {type: string, example: "Cliente creado exitosamente"}
            id_cliente: {type: integer, example: 5}
      400:
        description: Error de validación (Faltan datos)
    """
    try:
        data = request.get_json()
        if 'nombre' not in data:
            return jsonify({"error": "El campo 'nombre' es obligatorio"}), 400

        nuevo_cliente = Cliente(
            nombre=data['nombre'],
            telefono=data.get('telefono', ''),
            direccion=data.get('direccion', ''),
            nit_cedula=data.get('nit_cedula', '')
        )
        
        db.session.add(nuevo_cliente)
        db.session.commit()
        
        return jsonify({
            "mensaje": "Cliente creado exitosamente", 
            "id_cliente": nuevo_cliente.id_cliente
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# --- 4. ACTUALIZAR UN CLIENTE (PUT) ---
@clientes_bp.route('/<int:id_cliente>', methods=['PUT'])
def update_cliente(id_cliente):
    """
    Actualizar los datos de un cliente existente
    ---
    tags:
      - Clientes
    parameters:
      - in: path
        name: id_cliente
        type: integer
        required: true
        description: ID del cliente a editar
      - in: body
        name: body
        description: Datos a actualizar
        schema:
          type: object
          properties:
            nombre: {type: string, example: "Nombre Actualizado SAS"}
            telefono: {type: string, example: "3001112233"}
            direccion: {type: string, example: "Nueva Calle #123, Girardot"}
            nit_cedula: {type: string, example: "800555444-1"}
    responses:
      200:
        description: Cliente actualizado correctamente
      404:
        description: Cliente no encontrado
    """
    try:
        cliente = db.session.get(Cliente, id_cliente)
        if not cliente:
            return jsonify({"error": "Cliente no encontrado"}), 404

        data = request.get_json()
        
        cliente.nombre = data.get('nombre', cliente.nombre)
        cliente.telefono = data.get('telefono', cliente.telefono)
        cliente.direccion = data.get('direccion', cliente.direccion)
        cliente.nit_cedula = data.get('nit_cedula', cliente.nit_cedula)

        db.session.commit()
        return jsonify({"mensaje": "Cliente actualizado correctamente"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# --- 5. ELIMINAR UN CLIENTE (DELETE) ---
@clientes_bp.route('/<int:id_cliente>', methods=['DELETE'])
def delete_cliente(id_cliente):
    """
    Eliminar un cliente del sistema
    ---
    tags:
      - Clientes
    parameters:
      - in: path
        name: id_cliente
        type: integer
        required: true
        description: ID del cliente a eliminar
    responses:
      200:
        description: Cliente eliminado exitosamente
      400:
        description: El cliente tiene pedidos asociados y no puede borrarse
      404:
        description: Cliente no encontrado
    """
    try:
        cliente = db.session.get(Cliente, id_cliente)
        if not cliente:
            return jsonify({"error": "Cliente no encontrado"}), 404

        db.session.delete(cliente)
        db.session.commit()
        return jsonify({"mensaje": "Cliente eliminado exitosamente"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "No se puede eliminar el cliente. Verifique que no tenga pedidos asociados."}), 400