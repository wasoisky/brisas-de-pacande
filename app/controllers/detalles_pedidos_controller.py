from flask import Blueprint, jsonify
from app.models.detalle_pedido import DetallePedido
from app import db

detalles_pedidos_bp = Blueprint('detalles_pedidos', __name__, url_prefix='/api/detalles-pedidos')

@detalles_pedidos_bp.route('/', methods=['GET'])
def get_detalles_pedidos():
    """
    Listar el desglose de productos de todas las ventas
    ---
    tags:
      - Detalle Pedido
    responses:
      200:
        description: Lista detallada de productos vendidos obtenida con éxito
        schema:
          type: array
          items:
            properties:
              id_pedido:
                type: integer
                example: 10
                description: ID de la factura o pedido principal
              id_producto:
                type: integer
                example: 2
                description: ID del producto terminado (Ej. Botellón 20L)
              cantidad:
                type: integer
                example: 5
              subtotal:
                type: number
                example: 60000.00
                description: Valor total de esta línea (Cantidad x Precio Histórico)
    """
    try:
        detalles = DetallePedido.query.all()
        return jsonify([{
            "id_pedido": d.id_pedido,
            "id_producto": d.id_producto,
            "cantidad": d.cantidad,
            "subtotal": float(d.subtotal)
        } for d in detalles]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500