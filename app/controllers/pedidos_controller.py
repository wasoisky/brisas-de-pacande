from flask import Blueprint, request, jsonify
from app import db
from app.models.pedido import Pedido
from app.models.detalle_pedido import DetallePedido
from app.models.producto import Producto
from app.models.flujo_caja import FlujoCaja

pedidos_bp = Blueprint('pedidos', __name__, url_prefix='/api/pedidos')

# --- 1. LISTAR TODOS LOS PEDIDOS (GET) ---
@pedidos_bp.route('/', methods=['GET'])
def get_pedidos():
    """
    Listar todos los pedidos realizados (Resumen financiero)
    ---
    tags:
      - Pedidos
    responses:
      200:
        description: Lista de pedidos obtenida con éxito
        schema:
          type: array
          items:
            properties:
              id_pedido: {type: integer, example: 1}
              id_cliente: {type: integer, example: 5}
              id_empleado: {type: integer, example: 2}
              fecha_hora: {type: string, example: "2026-05-09 14:20:00"}
              total_pedido: {type: number, example: 150000.0}
              estado: {type: string, example: "PENDIENTE"}
    """
    try:
        pedidos = Pedido.query.all()
        resultado = []
        for p in pedidos:
            resultado.append({
                "id_pedido": p.id_pedido,
                "id_cliente": p.id_cliente,
                "id_empleado": p.id_empleado,
                "fecha_hora": p.fecha_hora.strftime('%Y-%m-%d %H:%M:%S'),
                "total_pedido": float(p.total_pedido),
                "estado": p.estado
            })
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 2. OBTENER DETALLE DE UN PEDIDO (GET) ---
@pedidos_bp.route('/<int:id_pedido>', methods=['GET'])
def get_pedido(id_pedido):
    """
    Ver información detallada y lista de productos de un pedido
    ---
    tags:
      - Pedidos
    parameters:
      - in: path
        name: id_pedido
        type: integer
        required: true
        description: ID del pedido a consultar
    responses:
      200:
        description: Detalle completo del pedido y sus ítems
        schema:
          properties:
            id_pedido: {type: integer}
            total: {type: number}
            estado: {type: string}
            items:
              type: array
              items:
                properties:
                  id_producto: {type: integer}
                  cantidad: {type: integer}
                  precio_unitario: {type: number}
                  subtotal: {type: number}
      404:
        description: Pedido no encontrado
    """
    try:
        pedido = db.session.get(Pedido, id_pedido)
        if not pedido:
            return jsonify({"error": "Pedido no encontrado"}), 404

        detalles = []
        for d in pedido.detalles:
            detalles.append({
                "id_producto": d.id_producto,
                "cantidad": d.cantidad,
                "precio_unitario": float(d.precio_unitario_historico),
                "subtotal": float(d.subtotal)
            })

        return jsonify({
            "id_pedido": pedido.id_pedido,
            "id_cliente": pedido.id_cliente,
            "fecha": pedido.fecha_hora.strftime('%Y-%m-%d %H:%M:%S'),
            "total": float(pedido.total_pedido),
            "estado": pedido.estado,
            "items": detalles
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 3. CREAR PEDIDO (POST) ---
@pedidos_bp.route('/', methods=['POST'])
def crear_pedido():
    """
    Registrar venta: Descuenta stock y genera ingreso en caja automáticamente
    ---
    tags:
      - Pedidos
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [id_cliente, id_empleado, detalles]
          properties:
            id_cliente: {type: integer, example: 1}
            id_empleado: {type: integer, example: 1}
            detalles:
              type: array
              items:
                type: object
                properties:
                  id_producto: {type: integer, example: 1}
                  cantidad: {type: integer, example: 10}
    responses:
      201:
        description: Pedido procesado, inventario actualizado e ingreso registrado
      400:
        description: Stock insuficiente o datos inválidos
    """
    try:
        data = request.get_json()
        id_cliente = data.get('id_cliente')
        id_empleado = data.get('id_empleado')
        detalles_json = data.get('detalles', [])

        if not id_cliente or not id_empleado or not detalles_json:
            return jsonify({"error": "Faltan datos requeridos"}), 400

        nuevo_pedido = Pedido(id_cliente=id_cliente, id_empleado=id_empleado, total_pedido=0.00)
        db.session.add(nuevo_pedido)
        db.session.flush() 

        total_calculado = 0

        for item in detalles_json:
            id_producto = item.get('id_producto')
            cantidad_comprada = item.get('cantidad')
            producto = db.session.get(Producto, id_producto)
            
            if not producto or producto.stock_disponible < cantidad_comprada:
                raise ValueError(f"Producto {id_producto} no disponible o stock insuficiente.")

            precio_historico = producto.precio_venta_actual
            subtotal = precio_historico * cantidad_comprada
            total_calculado += subtotal

            nuevo_detalle = DetallePedido(
                id_pedido=nuevo_pedido.id_pedido,
                id_producto=id_producto,
                cantidad=cantidad_comprada,
                precio_unitario_historico=precio_historico,
                subtotal=subtotal
            )
            db.session.add(nuevo_detalle)
            producto.stock_disponible -= cantidad_comprada

        nuevo_pedido.total_pedido = total_calculado

        movimiento_caja = FlujoCaja(
            tipo_movimiento='INGRESO',
            concepto=f"Venta Pedido #{nuevo_pedido.id_pedido}",
            monto=total_calculado,
            id_pedido=nuevo_pedido.id_pedido,
            id_empleado=id_empleado
        )
        db.session.add(movimiento_caja)
        db.session.commit()

        return jsonify({
            "mensaje": "Pedido registrado exitosamente", 
            "id_pedido": nuevo_pedido.id_pedido, 
            "total": float(total_calculado)
        }), 201

    except ValueError as ve:
        db.session.rollback()
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Error de base de datos: {str(e)}"}), 500

# --- 4. ACTUALIZAR ESTADO (PUT) ---
@pedidos_bp.route('/<int:id_pedido>', methods=['PUT'])
def update_pedido(id_pedido):
    """
    Cambiar el estado logístico del pedido
    ---
    tags:
      - Pedidos
    parameters:
      - in: path
        name: id_pedido
        type: integer
        required: true
      - in: body
        name: body
        schema:
          type: object
          properties:
            estado: 
              type: string
              enum: [PENDIENTE, ENTREGADO, CANCELADO]
              example: "ENTREGADO"
    responses:
      200:
        description: Estado actualizado
    """
    try:
        pedido = db.session.get(Pedido, id_pedido)
        if not pedido:
            return jsonify({"error": "Pedido no encontrado"}), 404

        data = request.get_json()
        pedido.estado = data.get('estado', pedido.estado)

        db.session.commit()
        return jsonify({"mensaje": "Estado del pedido actualizado"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# --- 5. ELIMINAR (DELETE) ---
@pedidos_bp.route('/<int:id_pedido>', methods=['DELETE'])
def delete_pedido(id_pedido):
    """
    Eliminar pedido, sus detalles y su registro de caja asociado
    ---
    tags:
      - Pedidos
    parameters:
      - in: path
        name: id_pedido
        type: integer
        required: true
    responses:
      200:
        description: Pedido y registros vinculados eliminados correctamente
    """
    try:
        pedido = db.session.get(Pedido, id_pedido)
        if not pedido:
            return jsonify({"error": "Pedido no encontrado"}), 404

        DetallePedido.query.filter_by(id_pedido=id_pedido).delete()
        FlujoCaja.query.filter_by(id_pedido=id_pedido).delete()
        db.session.delete(pedido)
        
        db.session.commit()
        return jsonify({"mensaje": "Pedido y registros asociados eliminados"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"No se pudo eliminar: {str(e)}"}), 400