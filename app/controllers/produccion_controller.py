from flask import Blueprint, request, jsonify
from app import db
from app.models.produccion import Produccion
from app.models.consumo_insumo import ConsumoInsumo
from app.models.produccion_final import ProduccionFinal
from app.models.insumo import Insumo
from app.models.producto import Producto

produccion_bp = Blueprint('produccion', __name__, url_prefix='/api/produccion')

# --- 1. LISTAR HISTORIAL DE PRODUCCIÓN (GET) ---
@produccion_bp.route('/', methods=['GET'])
def listar_turnos():
    """
    Listar todos los turnos de producción registrados
    ---
    tags:
      - Producción
    responses:
      200:
        description: Historial de producción obtenido con éxito
        schema:
          type: array
          items:
            properties:
              id_produccion: {type: integer, example: 1}
              fecha: {type: string, example: "2026-05-09"}
              observaciones: {type: string, example: "Turno mañana"}
    """
    try:
        turnos = Produccion.query.all()
        return jsonify([{
            "id_produccion": t.id_produccion, 
            "fecha": t.fecha_turno.strftime('%Y-%m-%d'), 
            "observaciones": t.observaciones
        } for t in turnos]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 2. VER DETALLE DE UN TURNO (GET) ---
@produccion_bp.route('/<int:id_produccion>', methods=['GET'])
def get_turno(id_produccion):
    """
    Consultar detalle de consumos y resultados de un turno específico
    ---
    tags:
      - Producción
    parameters:
      - name: id_produccion
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Detalle del proceso de transformación
      404:
        description: Turno no encontrado
    """
    try:
        turno = db.session.get(Produccion, id_produccion)
        if not turno: return jsonify({"error": "Turno no encontrado"}), 404

        consumos = [{"id_insumo": c.id_insumo, "cantidad": c.cantidad_utilizada} for c in turno.consumos]
        resultados = [{"id_producto": p.id_producto, "cantidad": p.cantidad_producida} for p in turno.productos_finales]

        return jsonify({
            "id_produccion": turno.id_produccion,
            "fecha": turno.fecha_turno.strftime('%Y-%m-%d'),
            "id_empleado": turno.id_empleado,
            "consumos": consumos,
            "productos_resultantes": resultados
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 3. REGISTRAR TURNO DE PRODUCCIÓN (POST) ---
@produccion_bp.route('/', methods=['POST'])
def registrar_turno():
    """
    Registrar producción (Transformar Insumos en Productos)
    ---
    tags:
      - Producción
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [id_empleado, consumos, productos_resultantes]
          properties:
            id_empleado: {type: integer, example: 1}
            observaciones: {type: string, example: "Envasado de 50 botellones 20L"}
            consumos:
              type: array
              items:
                type: object
                properties:
                  id_insumo: {type: integer, example: 1, description: "ID de la tapa o etiqueta"}
                  cantidad: {type: integer, example: 50}
            productos_resultantes:
              type: array
              items:
                type: object
                properties:
                  id_producto: {type: integer, example: 1, description: "ID del botellón terminado"}
                  cantidad: {type: integer, example: 50}
    responses:
      201:
        description: Turno registrado, stock de insumos restado y stock de productos sumado
      400:
        description: Error (Ej. Insumos insuficientes)
    """
    try:
        data = request.get_json()
        nuevo_turno = Produccion(
            id_empleado=data['id_empleado'], 
            observaciones=data.get('observaciones', '')
        )
        db.session.add(nuevo_turno)
        db.session.flush()

        # 1. PROCESAR CONSUMO DE INSUMOS
        for c in data['consumos']:
            insumo = db.session.get(Insumo, c['id_insumo'])
            if not insumo: raise ValueError(f"Insumo ID {c['id_insumo']} no existe")
            if insumo.stock_disponible < c['cantidad']:
                raise ValueError(f"No hay suficiente {insumo.nombre}. Disponible: {insumo.stock_disponible}")
            
            insumo.stock_disponible -= c['cantidad']
            consumo_reg = ConsumoInsumo(
                id_produccion=nuevo_turno.id_produccion, 
                id_insumo=c['id_insumo'], 
                cantidad_utilizada=c['cantidad']
            )
            db.session.add(consumo_reg)

        # 2. PROCESAR PRODUCTOS TERMINADOS
        for p in data['productos_resultantes']:
            producto = db.session.get(Producto, p['id_producto'])
            if not producto: raise ValueError(f"Producto ID {p['id_producto']} no existe")
            
            producto.stock_disponible += p['cantidad']
            produccion_reg = ProduccionFinal(
                id_produccion=nuevo_turno.id_produccion, 
                id_producto=p['id_producto'], 
                cantidad_producida=p['cantidad']
            )
            db.session.add(produccion_reg)

        db.session.commit()
        return jsonify({
            "mensaje": "Turno de producción registrado con éxito", 
            "id_produccion": nuevo_turno.id_produccion
        }), 201
    except ValueError as ve:
        db.session.rollback()
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500