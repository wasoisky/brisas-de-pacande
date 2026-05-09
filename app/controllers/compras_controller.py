from flask import Blueprint, request, jsonify
from app import db
from app.models.compra import Compra
from app.models.detalle_compra import DetalleCompra
from app.models.insumo import Insumo
from app.models.flujo_caja import FlujoCaja

compras_bp = Blueprint('compras', __name__, url_prefix='/api/compras')

# --- 1. LISTAR TODAS LAS COMPRAS (GET) ---
@compras_bp.route('/', methods=['GET'])
def get_compras():
    """
    Consultar historial de compras a proveedores
    ---
    tags:
      - Compras
    responses:
      200:
        description: Lista de compras obtenida
        schema:
          type: array
          items:
            properties:
              id_compra: {type: integer, example: 1}
              id_proveedor: {type: integer, example: 2}
              id_empleado: {type: integer, example: 1}
              fecha: {type: string, example: "2026-05-09 10:30:00"}
              total: {type: number, example: 550000.0}
    """
    try:
        compras = Compra.query.all()
        resultado = []
        for c in compras:
            resultado.append({
                "id_compra": c.id_compra,
                "id_proveedor": c.id_proveedor,
                "id_empleado": c.id_empleado,
                "fecha": c.fecha_hora.strftime('%Y-%m-%d %H:%M:%S'),
                "total": float(c.total_compra)
            })
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 2. VER DETALLE DE UNA COMPRA (GET) ---
@compras_bp.route('/<int:id_compra>', methods=['GET'])
def get_compra(id_compra):
    """
    Ver detalle de insumos de una compra específica
    ---
    tags:
      - Compras
    parameters:
      - name: id_compra
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Información detallada de la compra
        schema:
          properties:
            id_compra: {type: integer}
            total: {type: number}
            items:
              type: array
              items:
                properties:
                  id_insumo: {type: integer}
                  cantidad: {type: integer}
                  costo_unitario: {type: number}
                  subtotal: {type: number}
      404:
        description: Compra no encontrada
    """
    try:
        compra = db.session.get(Compra, id_compra)
        if not compra: return jsonify({"error": "Compra no encontrada"}), 404

        items = []
        for d in compra.detalles:
            items.append({
                "id_insumo": d.id_insumo,
                "cantidad": d.cantidad,
                "costo_unitario": float(d.costo_unitario),
                "subtotal": float(d.subtotal)
            })

        return jsonify({
            "id_compra": compra.id_compra,
            "id_proveedor": compra.id_proveedor,
            "total": float(compra.total_compra),
            "items": items
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 3. REGISTRAR UNA COMPRA (POST) ---
@compras_bp.route('/', methods=['POST'])
def registrar_compra():
    """
    Registrar nueva compra (Aumenta stock y genera egreso en caja)
    ---
    tags:
      - Compras
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [id_proveedor, id_empleado, detalles]
          properties:
            id_proveedor: {type: integer, example: 1}
            id_empleado: {type: integer, example: 1}
            detalles:
              type: array
              items:
                type: object
                properties:
                  id_insumo: {type: integer, example: 1}
                  cantidad: {type: integer, example: 1000}
                  costo_unitario: {type: number, example: 150.50}
    responses:
      201:
        description: Compra registrada, stock actualizado y egreso contable generado
      400:
        description: Error en los datos o insumo no existente
    """
    try:
        data = request.get_json()
        nueva_compra = Compra(
            id_proveedor=data['id_proveedor'], 
            id_empleado=data['id_empleado'], 
            total_compra=0
        )
        db.session.add(nueva_compra)
        db.session.flush()

        total_acumulado = 0
        for item in data['detalles']:
            insumo = db.session.get(Insumo, item['id_insumo'])
            if not insumo: raise ValueError(f"Insumo {item['id_insumo']} no existe")

            subtotal = item['cantidad'] * item['costo_unitario']
            total_acumulado += subtotal

            detalle = DetalleCompra(
                id_compra=nueva_compra.id_compra,
                id_insumo=item['id_insumo'],
                cantidad=item['cantidad'],
                costo_unitario=item['costo_unitario'],
                subtotal=subtotal
            )
            db.session.add(detalle)
            
            # SUMAR AL STOCK
            insumo.stock_disponible += item['cantidad']

        nueva_compra.total_compra = total_acumulado

        # REGISTRAR SALIDA DE DINERO
        movimiento = FlujoCaja(
            tipo_movimiento='EGRESO',
            concepto=f"Compra Insumos #{nueva_compra.id_compra}",
            monto=total_acumulado,
            id_empleado=data['id_empleado']
        )
        db.session.add(movimiento)
        
        db.session.commit()
        return jsonify({"mensaje": "Compra exitosa", "id": nueva_compra.id_compra}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400

# --- 4. ELIMINAR COMPRA (DELETE) ---
@compras_bp.route('/<int:id_compra>', methods=['DELETE'])
def delete_compra(id_compra):
    """
    Eliminar registro de compra (Anulación)
    ---
    tags:
      - Compras
    parameters:
      - name: id_compra
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Compra y sus detalles eliminados
      404:
        description: Compra no encontrada
    """
    try:
        compra = db.session.get(Compra, id_compra)
        if not compra: return jsonify({"error": "No encontrada"}), 404
        
        DetalleCompra.query.filter_by(id_compra=id_compra).delete()
        db.session.delete(compra)
        db.session.commit()
        return jsonify({"mensaje": "Compra eliminada"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400