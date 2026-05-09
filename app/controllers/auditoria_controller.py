from flask import Blueprint, request, jsonify
from app.models.auditoria import Auditoria
from app.models.producto import Producto
from app.models.insumo import Insumo
from app import db

auditoria_bp = Blueprint('auditoria', __name__, url_prefix='/api/auditoria')

# --- 1. LISTAR AJUSTES (GET) ---
@auditoria_bp.route('/', methods=['GET'])
def get_auditorias():
    """
    Consultar el historial de ajustes manuales (Trazabilidad)
    ---
    tags:
      - Auditoría
    responses:
      200:
        description: Historial de ajustes obtenido correctamente
        schema:
          type: array
          items:
            properties:
              id: {type: integer}
              fecha: {type: string}
              item: {type: string}
              cambio: {type: string}
              motivo: {type: string}
    """
    try:
        logs = Auditoria.query.all()
        return jsonify([{
            "id": a.id_auditoria,
            "fecha": a.fecha.strftime('%Y-%m-%d %H:%M:%S'),
            "item": f"{a.tipo_item} (ID: {a.id_item})",
            "cambio": f"{a.valor_anterior} -> {a.valor_nuevo}",
            "motivo": a.motivo
        } for a in logs]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 2. AJUSTAR STOCK DE PRODUCTO (POST) ---
@auditoria_bp.route('/ajustar-producto', methods=['POST'])
def ajustar_producto():
    """
    Registrar ajuste manual de PRODUCTO (Daños, vencimientos, etc.)
    ---
    tags:
      - Auditoría
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [id_producto, id_empleado, nuevo_stock, motivo]
          properties:
            id_producto: {type: integer, example: 1}
            id_empleado: {type: integer, example: 1}
            nuevo_stock: {type: integer, example: 50}
            motivo: {type: string, example: "Botellón devuelto por cliente con fuga"}
    responses:
      201:
        description: Ajuste registrado y stock actualizado
      404:
        description: El producto no existe
    """
    try:
        data = request.get_json()
        producto = db.session.get(Producto, data['id_producto'])
        if not producto: 
            return jsonify({"error": "Producto no encontrado"}), 404

        v_anterior = producto.stock_disponible
        producto.stock_disponible = data['nuevo_stock']

        log = Auditoria(
            id_empleado=data['id_empleado'],
            tipo_item='PRODUCTO',
            id_item=data['id_producto'],
            valor_anterior=v_anterior,
            valor_nuevo=data['nuevo_stock'],
            motivo=data['motivo']
        )
        db.session.add(log)
        db.session.commit()
        return jsonify({"mensaje": "Stock de producto ajustado correctamente"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400

# --- 3. AJUSTAR STOCK DE INSUMO (POST) ---
@auditoria_bp.route('/ajustar-insumo', methods=['POST'])
def ajustar_insumo():
    """
    Registrar ajuste manual de INSUMO (Pérdida de tapas, etiquetas, etc.)
    ---
    tags:
      - Auditoría
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [id_insumo, id_empleado, nuevo_stock, motivo]
          properties:
            id_insumo: {type: integer, example: 1}
            id_empleado: {type: integer, example: 1}
            nuevo_stock: {type: integer, example: 500}
            motivo: {type: string, example: "Error en conteo inicial de tapas"}
    responses:
      201:
        description: Ajuste de insumo registrado
    """
    try:
        data = request.get_json()
        insumo = db.session.get(Insumo, data['id_insumo'])
        if not insumo: 
            return jsonify({"error": "Insumo no encontrado"}), 404

        v_anterior = insumo.stock_disponible
        insumo.stock_disponible = data['nuevo_stock']

        log = Auditoria(
            id_empleado=data['id_empleado'],
            tipo_item='INSUMO',
            id_item=data['id_insumo'],
            valor_anterior=v_anterior,
            valor_nuevo=data['nuevo_stock'],
            motivo=data['motivo']
        )
        db.session.add(log)
        db.session.commit()
        return jsonify({"mensaje": "Stock de insumo ajustado correctamente"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400