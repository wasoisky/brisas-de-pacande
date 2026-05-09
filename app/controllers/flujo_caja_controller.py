from flask import Blueprint, request, jsonify
from app.models.flujo_caja import FlujoCaja
from app import db

flujo_caja_bp = Blueprint('flujo_caja', __name__, url_prefix='/api/flujo-caja')

# --- 1. LISTAR MOVIMIENTOS (GET) ---
@flujo_caja_bp.route('/', methods=['GET'])
def get_movimientos():
    """
    Listar historial financiero (Ingresos y Egresos)
    ---
    tags:
      - Flujo de Caja
    responses:
      200:
        description: Historial de movimientos obtenido con éxito
        schema:
          type: array
          items:
            properties:
              id_movimiento: {type: integer, example: 1}
              fecha: {type: string, example: "2026-05-09 12:00:00"}
              tipo: {type: string, example: "INGRESO"}
              concepto: {type: string, example: "Venta Pedido #10"}
              monto: {type: number, example: 120000.0}
              id_pedido: {type: integer, description: "Nulo si es gasto manual"}
              id_empleado: {type: integer}
    """
    try:
        movimientos = FlujoCaja.query.all()
        return jsonify([{
            "id_movimiento": m.id_movimiento,
            "fecha": m.fecha_hora.strftime('%Y-%m-%d %H:%M:%S'),
            "tipo": m.tipo_movimiento,
            "concepto": m.concepto,
            "monto": float(m.monto),
            "id_pedido": m.id_pedido,
            "id_empleado": m.id_empleado
        } for m in movimientos]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 2. CONSULTAR MOVIMIENTO ESPECÍFICO (GET) ---
@flujo_caja_bp.route('/<int:id_movimiento>', methods=['GET'])
def get_movimiento(id_movimiento):
    """
    Consultar un movimiento contable por ID
    ---
    tags:
      - Flujo de Caja
    parameters:
      - name: id_movimiento
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Detalle del movimiento encontrado
      404:
        description: Movimiento no encontrado
    """
    try:
        m = db.session.get(FlujoCaja, id_movimiento)
        if not m: return jsonify({"error": "Movimiento no encontrado"}), 404
        return jsonify({
            "id_movimiento": m.id_movimiento,
            "fecha": m.fecha_hora.strftime('%Y-%m-%d %H:%M:%S'),
            "tipo": m.tipo_movimiento,
            "concepto": m.concepto,
            "monto": float(m.monto),
            "id_pedido": m.id_pedido,
            "id_empleado": m.id_empleado
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 3. REGISTRAR MOVIMIENTO MANUAL (POST) ---
@flujo_caja_bp.route('/', methods=['POST'])
def registrar_movimiento_manual():
    """
    Registrar un ingreso o egreso manual (Servicios, Nómina, etc.)
    ---
    tags:
      - Flujo de Caja
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [tipo_movimiento, concepto, monto]
          properties:
            tipo_movimiento: 
              type: string
              enum: [INGRESO, EGRESO]
              example: "EGRESO"
            concepto: 
              type: string
              example: "Pago de servicios públicos - Sede Melgar"
            monto: 
              type: number
              example: 185000.50
            id_empleado: 
              type: integer
              example: 1
    responses:
      201:
        description: Movimiento financiero registrado exitosamente
      400:
        description: Error en los datos enviados
    """
    try:
        data = request.get_json()
        
        # Validación básica de tipos
        if data['tipo_movimiento'] not in ['INGRESO', 'EGRESO']:
            return jsonify({"error": "El tipo debe ser INGRESO o EGRESO"}), 400

        nuevo = FlujoCaja(
            tipo_movimiento=data['tipo_movimiento'],
            concepto=data['concepto'],
            monto=data['monto'],
            id_empleado=data.get('id_empleado')
        )
        db.session.add(nuevo)
        db.session.commit()
        return jsonify({
            "mensaje": "Movimiento registrado correctamente", 
            "id_movimiento": nuevo.id_movimiento
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400