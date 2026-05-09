from flask import Blueprint, jsonify
from app.models.detalle_compra import DetalleCompra
from app import db

detalles_compras_bp = Blueprint('detalles_compras', __name__, url_prefix='/api/detalles-compras')

@detalles_compras_bp.route('/', methods=['GET'])
def get_detalles_compras():
    """
    Listar el desglose de todos los renglones de compras
    ---
    tags:
      - Detalle Compra
    responses:
      200:
        description: Lista detallada de insumos comprados obtenida con éxito
        schema:
          type: array
          items:
            properties:
              id_compra:
                type: integer
                example: 1
                description: Vínculo con la cabecera de la compra
              id_insumo:
                type: integer
                example: 3
                description: Vínculo con la materia prima (Insumo)
              cantidad:
                type: integer
                example: 1000
              costo_unitario:
                type: number
                example: 120.50
                description: Precio pactado por unidad en esta compra específica
    """
    try:
        detalles = DetalleCompra.query.all()
        return jsonify([{
            "id_compra": d.id_compra,
            "id_insumo": d.id_insumo,
            "cantidad": d.cantidad,
            "costo_unitario": float(d.costo_unitario)
        } for d in detalles]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500