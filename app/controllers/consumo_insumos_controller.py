from flask import Blueprint, jsonify
from app.models.consumo_insumo import ConsumoInsumo
from app import db

consumo_insumos_bp = Blueprint('consumo_insumos', __name__, url_prefix='/api/consumo-insumos')

@consumo_insumos_bp.route('/', methods=['GET'])
def get_consumo_insumos():
    """
    Listar el histórico de materiales gastados en producción
    ---
    tags:
      - Consumo Insumo
    responses:
      200:
        description: Lista de consumos detallada obtenida con éxito
        schema:
          type: array
          items:
            properties:
              id_produccion: 
                type: integer
                example: 1
                description: ID del turno de producción asociado
              id_insumo: 
                type: integer
                example: 5
                description: ID del material gastado (tapas, etiquetas, etc.)
              cantidad: 
                type: integer
                example: 100
                description: Cantidad neta utilizada en el proceso
    """
    try:
        consumos = ConsumoInsumo.query.all()
        return jsonify([{
            "id_produccion": c.id_produccion,
            "id_insumo": c.id_insumo,
            "cantidad": c.cantidad_utilizada
        } for c in consumos]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500