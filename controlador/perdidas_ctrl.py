from flask import Blueprint, jsonify, request
from modelo.perdidas_dao import PerdidasDao

# 1. Creamos el Blueprint para las pérdidas
perdidas_bp = Blueprint('perdidas_bp', __name__)

# 2. Instanciamos tu DAO
dao_perdidas = PerdidasDao()

# ==========================================
# ENDPOINT: Listar las pérdidas/mermas actuales (GET)
# ==========================================
@perdidas_bp.route('/api/perdidas/listar', methods=['GET'])
def listar_mermas():
    try:
        # 1. Traemos la lista desde tu DAO
        lista_mermas = dao_perdidas.listar_perdidas()
        
        # 2. Curamos los datos (Postgres manda Decimal, JSON ocupa float)
        for renglon in lista_mermas:
            renglon["inicial"] = float(renglon["inicial"]) if renglon["inicial"] is not None else 0.0
            renglon["fisico"] = float(renglon["fisico"]) if renglon["fisico"] is not None else 0.0
            renglon["merma"] = float(renglon["merma"]) if renglon["merma"] is not None else 0.0

        # 3. Respondemos con todo listo para Angular
        return jsonify({
            "status": "success",
            "total_registros": len(lista_mermas),
            "data": lista_mermas
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# ==========================================
# ENDPOINT: Ejecutar el corte de inventario (POST)
# ==========================================
@perdidas_bp.route('/api/perdidas/corte', methods=['POST'])
def realizar_corte():
    try:
        # Disparamos el procedure de Postgres desde el DAO
        fue_exitoso = dao_perdidas.ejecutar_corte_quincenal()

        if fue_exitoso:
            return jsonify({
                "status": "success",
                "message": "¡Corte de inventario completado con éxito! El historial se ha guardado y las mermas se reiniciaron."
            }), 201
        else:
            return jsonify({
                "status": "error",
                "message": "No se pudo realizar el corte de inventario. Revisa los logs del servidor."
            }), 400

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    
# ==========================================
# ENDPOINT: Listar el historial de cortes de inventario (GET)
# ==========================================
@perdidas_bp.route('/api/perdidas/historial', methods=['GET'])
def listar_historial():
    try:
        # 1. Le pedimos los cortes al DAO
        lista_cortes = dao_perdidas.listar_historial_cortes()
        
        # 2. Respondemos con éxito
        return jsonify({
            "status": "success",
            "total_registros": len(lista_cortes),
            "data": lista_cortes
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# ==========================================
# ENDPOINT: Ver detalle de un corte histórico (GET)
# ==========================================
@perdidas_bp.route('/api/perdidas/historial/detalle/<int:id_corte>', methods=['GET'])
def ver_detalle_corte(id_corte):
    try:
        # 1. Le pedimos la "foto" de las mermas al DAO usando el ID de la URL
        detalles_corte = dao_perdidas.ver_detalle_corte_historico(id_corte)
        
        # 2. Curamos los números (Postgres manda Decimal, JSON ocupa float)
        for renglon in detalles_corte:
            renglon["inicial"] = float(renglon["inicial"]) if renglon["inicial"] is not None else 0.0
            renglon["fisico"] = float(renglon["fisico"]) if renglon["fisico"] is not None else 0.0
            renglon["merma"] = float(renglon["merma"]) if renglon["merma"] is not None else 0.0

        # 3. Respondemos con todo listo para que Angular dibuje la tabla
        return jsonify({
            "status": "success",
            "folio_corte": id_corte,
            "total_esencias": len(detalles_corte),
            "data": detalles_corte
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# ==========================================
# ENDPOINT: Filtrar el historial de cortes por fecha (POST)
# ==========================================
@perdidas_bp.route('/api/perdidas/historial/filtrar', methods=['POST'])
def filtrar_historial_cortes():
    try:
        datos = request.json
        
        # Validamos que nos manden la fecha
        if not datos or 'fecha_inicio' not in datos:
            return jsonify({
                "status": "error", 
                "message": "Falta la 'fecha_inicio' para poder buscar."
            }), 400

        fecha_inicio = datos['fecha_inicio']

        # 1. Le pedimos los cortes filtrados al DAO
        lista_cortes = dao_perdidas.listar_historial_por_fecha(fecha_inicio)

        # 2. Respondemos
        return jsonify({
            "status": "success",
            "mensaje": f"Mostrando cortes desde {fecha_inicio} hasta hoy.",
            "total_registros": len(lista_cortes),
            "data": lista_cortes
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500