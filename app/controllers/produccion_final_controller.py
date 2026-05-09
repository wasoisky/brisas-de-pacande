from flask import Blueprint, jsonify
from app.models.produccion_final import ProduccionFinal
from app import db

produccion_final_bp = Blueprint('produccion_final', __name__, url_prefix='/api/produccion-final')

# --- 1. LISTAR TODA LA PRODUCCIÓN FINAL (GET) ---
@produccion_final_bp.route('/', methods=['GET'])
def get_produccion_final():
    """
    Listar todos los productos terminados en los turnos de producción
    ---
    tags:
      - Producción Final
    responses:
      200:
        description: Lista de productos resultantes obtenida con éxito
        schema:
          type: array
          items:
            properties:
              id_produccion:
                type: integer
                example: 1
                description: ID del turno de producción de origen
              id_producto:
                type: integer
                example: 2
                description: ID del producto terminado (Ej. Paca de 600ml)
              cantidad:
                type: integer
                example: 50
                description: Cantidad total envasada y lista para stock
    """
    try:
        registros = ProduccionFinal.query.all()
        return jsonify([{
            "id_produccion": r.id_produccion,
            "id_producto": r.id_producto,
            "cantidad": r.cantidad_producida
        } for r in registros]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 2. CONSULTAR RESULTADOS POR TURNO (GET) ---
@produccion_final_bp.route('/turno/<int:id_produccion>', methods=['GET'])
def get_produccion_por_turno(id_produccion):
    """
    Consultar qué productos salieron de un turno específico
    ---
    tags:
      - Producción Final
    parameters:
      - name: id_produccion
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Resultados del turno encontrados
      404:
        description: No hay registros para ese turno
    """
    try:
        resultados = ProduccionFinal.query.filter_by(id_produccion=id_produccion).all()
        if not resultados:
            return jsonify({"mensaje": "No se encontraron registros para este turno"}), 404
            
        return jsonify([{
            "id_producto": r.id_producto,
            "cantidad": r.cantidad_producida
        } for r in resultados]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500