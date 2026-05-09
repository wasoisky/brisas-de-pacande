from flask import Blueprint, request, jsonify
from app.models.empleado import Empleado
from app import db

empleados_bp = Blueprint('empleados', __name__, url_prefix='/api/empleados')

# --- 1. LISTAR TODOS (GET) ---
@empleados_bp.route('/', methods=['GET'])
def get_empleados():
    """
    Listar toda la nómina de la planta
    ---
    tags:
      - Empleados
    responses:
      200:
        description: Lista de empleados obtenida con éxito
        schema:
          type: array
          items:
            properties:
              id_empleado: {type: integer, example: 1}
              nombre: {type: string, example: "Juan Pérez"}
              cargo: {type: string, example: "Operario"}
    """
    try:
        empleados = Empleado.query.all()
        return jsonify([{"id_empleado": e.id_empleado, "nombre": e.nombre, "cargo": e.cargo} for e in empleados]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 2. CONSULTAR POR ID (GET) ---
@empleados_bp.route('/<int:id_empleado>', methods=['GET'])
def get_empleado(id_empleado):
    """
    Obtener detalles de un empleado específico
    ---
    tags:
      - Empleados
    parameters:
      - name: id_empleado
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Datos del empleado
      404:
        description: Empleado no encontrado
    """
    try:
        e = db.session.get(Empleado, id_empleado)
        if not e: return jsonify({"error": "Empleado no encontrado"}), 404
        return jsonify({
            "id_empleado": e.id_empleado, 
            "nombre": e.nombre, 
            "cargo": e.cargo, 
            "salario": float(e.salario)
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 3. REGISTRAR EMPLEADO (POST) ---
@empleados_bp.route('/', methods=['POST'])
def create_empleado():
    """
    Registrar un nuevo trabajador en el sistema
    ---
    tags:
      - Empleados
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [nombre, cargo, salario]
          properties:
            nombre: {type: string, example: "Juan Pérez"}
            cargo: {type: string, example: "Operario de Envasado"}
            salario: {type: number, example: 1300000}
    responses:
      201:
        description: Empleado registrado correctamente
    """
    try:
        data = request.get_json()
        nuevo = Empleado(nombre=data['nombre'], cargo=data['cargo'], salario=data['salario'])
        db.session.add(nuevo)
        db.session.commit()
        return jsonify({"id_empleado": nuevo.id_empleado, "mensaje": "Empleado registrado"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# --- 4. ACTUALIZAR (PUT) ---
@empleados_bp.route('/<int:id_empleado>', methods=['PUT'])
def update_empleado(id_empleado):
    """
    Actualizar información laboral de un empleado
    ---
    tags:
      - Empleados
    parameters:
      - name: id_empleado
        in: path
        type: integer
        required: true
      - in: body
        name: body
        schema:
          type: object
          properties:
            nombre: {type: string}
            cargo: {type: string}
            salario: {type: number}
    responses:
      200:
        description: Información actualizada
    """
    try:
        e = db.session.get(Empleado, id_empleado)
        if not e: return jsonify({"error": "No encontrado"}), 404
        data = request.get_json()
        
        e.nombre = data.get('nombre', e.nombre)
        e.cargo = data.get('cargo', e.cargo)
        e.salario = data.get('salario', e.salario)
        
        db.session.commit()
        return jsonify({"mensaje": "Datos actualizados correctamente"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# --- 5. ELIMINAR (DELETE) ---
@empleados_bp.route('/<int:id_empleado>', methods=['DELETE'])
def delete_empleado(id_empleado):
    """
    Dar de baja a un empleado (Solo si no tiene historial)
    ---
    tags:
      - Empleados
    parameters:
      - name: id_empleado
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Empleado eliminado
      400:
        description: Error de integridad (El empleado ha firmado ventas o producción)
    """
    try:
        e = db.session.get(Empleado, id_empleado)
        if not e: return jsonify({"error": "No encontrado"}), 404
        db.session.delete(e)
        db.session.commit()
        return jsonify({"mensaje": "Empleado eliminado correctamente"}), 200
    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "No se puede eliminar: el empleado tiene registros vinculados (compras, ventas o producción)."
        }), 400